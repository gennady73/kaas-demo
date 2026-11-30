// Offline TLS candidate. Compilation does not authorize behavior tests or deployment.
import java.io.InputStream;
import java.net.*;
import java.nio.file.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;
import javax.net.ssl.*;

class TlsBoundaryProbe {
  static final String HOST="kaas-dev-kafka-bootstrap.kaas-kafka.svc";
  static final String BAD_HOST="kaas-r3-hostname-mismatch.invalid";
  static final Path REAL_CA=Path.of("/trust/real/ca.crt");
  static final Path WRONG_CA=Path.of("/probe/wrong-ca.crt");
  static String fingerprint(X509Certificate c) throws Exception {
    return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(c.getEncoded()));
  }
  static List<X509Certificate> certificates(Path path) throws Exception {
    if (Files.size(path)>131072) throw new IllegalArgumentException();
    try (InputStream in=Files.newInputStream(path)) {
      var found=CertificateFactory.getInstance("X.509").generateCertificates(in);
      if (found.isEmpty() || found.size()>8) throw new IllegalArgumentException();
      List<X509Certificate> out=new ArrayList<>();
      for (var c:found) out.add((X509Certificate)c);
      return out;
    }
  }
  static boolean pkixPathFailure(Throwable e) {
    for (int i=0;e!=null && i<12;i++,e=e.getCause()) {
      if (e instanceof CertPathBuilderException) return true;
      if (e instanceof CertPathValidatorException &&
          ((CertPathValidatorException)e).getReason()==PKIXReason.NO_TRUST_ANCHOR) return true;
    }
    return false;
  }
  static boolean nativeDnsMismatch(CertificateException error) {
    // Exact JDK21.0.12 java.base bytecode inspected in compile-review evidence.
    // Algorithm/path failures and generic SSL/CertificateException are not names.
    if (error.getClass()!=CertificateException.class || error.getCause()!=null ||
        error.getSuppressed().length!=0) return false;
    StackTraceElement[] frames=error.getStackTrace();
    if (frames.length==0 || frames.length>64) return false;
    StackTraceElement origin=frames[0];
    if (!"java.base".equals(origin.getModuleName()) ||
        !"sun.security.util.HostnameChecker".equals(origin.getClassName()) ||
        !"matchDNS".equals(origin.getMethodName())) return false;
    for (StackTraceElement frame:frames) {
      if ("java.base".equals(frame.getModuleName()) &&
          "sun.security.ssl.X509TrustManagerImpl".equals(frame.getClassName()) &&
          "checkIdentity".equals(frame.getMethodName())) return true;
    }
    return false;
  }
  static final class ObservingTrust extends X509ExtendedTrustManager {
    final X509ExtendedTrustManager delegate;
    final String verifyHost;
    String leaf="none";
    boolean chainAccepted=false, chainRejected=false, endpointRejected=false;
    boolean hasGoodDns=false, hasBadDns=false, wildcardOrUnsupportedDns=false;
    ObservingTrust(X509ExtendedTrustManager d,String h) {delegate=d;verifyHost=h;}
    void inspect(X509Certificate[] chain) throws CertificateException {
      try {
        if (chain==null || chain.length==0 || chain.length>8) throw new CertificateException();
        for (var c:chain) c.checkValidity();
        leaf=fingerprint(chain[0]);
        var sans=chain[0].getSubjectAlternativeNames();
        if (sans==null) throw new CertificateException();
        for (var san:sans) {
          if (san.size()!=2 || !(san.get(0) instanceof Integer)) throw new CertificateException();
          if (((Integer)san.get(0))==2) {
            if (!(san.get(1) instanceof String)) throw new CertificateException();
            String dns=((String)san.get(1)).toLowerCase(Locale.ROOT);
            hasGoodDns |= dns.equals(HOST);
            hasBadDns |= dns.equals(BAD_HOST);
            // Deliberately narrow exact-DNS fixture. Wildcards are inconclusive,
            // never reimplemented using a permissive custom hostname matcher.
            wildcardOrUnsupportedDns |= dns.contains("*") || !dns.matches("[a-z0-9.-]+");
          }
        }
      } catch (CertificateException e) {throw e;}
      catch (Exception e) {throw new CertificateException();}
    }
    public void checkServerTrusted(X509Certificate[] chain,String auth,Socket socket) throws CertificateException {
      inspect(chain);
      // Observe chain validation separately; this does NOT replace the real
      // socket-aware trust manager, which still enforces HTTPS identification.
      try {delegate.checkServerTrusted(chain,auth);chainAccepted=true;}
      catch (CertificateException e) {chainRejected=pkixPathFailure(e);throw e;}
      try {delegate.checkServerTrusted(chain,auth,socket);}
      catch (CertificateException e) {
        endpointRejected=chainAccepted && verifyHost.equals(BAD_HOST) && hasGoodDns &&
            !hasBadDns && !wildcardOrUnsupportedDns && nativeDnsMismatch(e);
        throw e;
      }
    }
    public void checkServerTrusted(X509Certificate[] c,String a,SSLEngine e) throws CertificateException {throw new CertificateException();}
    public void checkServerTrusted(X509Certificate[] c,String a) throws CertificateException {throw new CertificateException();}
    public void checkClientTrusted(X509Certificate[] c,String a) throws CertificateException {throw new CertificateException();}
    public void checkClientTrusted(X509Certificate[] c,String a,Socket s) throws CertificateException {throw new CertificateException();}
    public void checkClientTrusted(X509Certificate[] c,String a,SSLEngine e) throws CertificateException {throw new CertificateException();}
    public X509Certificate[] getAcceptedIssuers() {return delegate.getAcceptedIssuers();}
  }
  static ObservingTrust trust(Path path,String hostname) throws Exception {
    KeyStore ks=KeyStore.getInstance(KeyStore.getDefaultType());ks.load(null,null);
    int i=0;
    for (var c:certificates(path)) ks.setCertificateEntry("ca-"+(i++),c);
    TrustManagerFactory f=TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());f.init(ks);
    for (var manager:f.getTrustManagers()) if (manager instanceof X509ExtendedTrustManager)
      return new ObservingTrust((X509ExtendedTrustManager)manager,hostname);
    throw new IllegalArgumentException();
  }
  static InetAddress backendAddress(String value) throws Exception {
    if (!value.matches("[0-9]{1,3}(\\.[0-9]{1,3}){3}")) throw new IllegalArgumentException();
    String[] parts=value.split("\\.");byte[] bytes=new byte[4];
    for (int i=0;i<4;i++) {
      int n=Integer.parseInt(parts[i]);
      if (n>255 || !Integer.toString(n).equals(parts[i])) throw new IllegalArgumentException();
      bytes[i]=(byte)n;
    }
    InetAddress address=InetAddress.getByAddress(bytes); // Numeric only; never DNS.
    if (!address.isSiteLocalAddress() || address.isLoopbackAddress() || address.isLinkLocalAddress() ||
        address.isAnyLocalAddress() || address.isMulticastAddress()) throw new IllegalArgumentException();
    return address;
  }
  static String connectPinned(Socket socket,InetAddress address,int port) throws Exception {
    socket.connect(new InetSocketAddress(address,port),5000);
    if (!socket.getInetAddress().equals(address)) throw new IllegalArgumentException();
    return socket.getInetAddress().getHostAddress();
  }
  static boolean leafMatches(String expected,String actual) {
    return expected.equals("none") || expected.equals(actual);
  }
  // Package-private seams for loopback fixtures; main's endpoint/paths remain fixed.
  static void configureSocket(SSLSocket socket) throws SocketException {
    socket.setSoTimeout(5000);SSLParameters params=socket.getSSLParameters();
    params.setEndpointIdentificationAlgorithm("HTTPS");
    // Empty SNI in all phases prevents the correct SNI name from overriding
    // the deliberate peer-name mismatch; HTTPS verification remains enabled.
    params.setServerNames(Collections.emptyList());socket.setSSLParameters(params);
    if (!"HTTPS".equals(socket.getSSLParameters().getEndpointIdentificationAlgorithm()))
      throw new IllegalArgumentException();
  }
  static String observeSocket(SSLSocket socket,ObservingTrust manager) throws Exception {
    socket.startHandshake();
    if (!manager.chainAccepted || !manager.hasGoodDns || manager.wildcardOrUnsupportedDns)
      throw new IllegalArgumentException();
    return "TLS_OK";
  }
  static String classifyHandshake(SSLHandshakeException error,ObservingTrust manager,String kind,String phase) {
    if (error.getSuppressed().length!=0) return "CLOSE_FAILED_INCONCLUSIVE";
    if (manager!=null && kind.equals("KCA") && phase.equals("negative") && manager.chainRejected)
      return "PKIX_CHAIN_REJECTED";
    if (manager!=null && kind.equals("KHOST") && phase.equals("negative") && manager.endpointRejected)
      return "ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN";
    return "TLS_FAILURE_INCONCLUSIVE";
  }
  public static void main(String[] args) {
    String phase="invalid",kind="invalid",outcome="INPUT_INVALID";
    ObservingTrust manager=null;int connections=0,code=21;String peerIp="none";
    try {
      if (args.length!=4 || !List.of("KCA","KHOST").contains(args[0]) ||
          !List.of("positive_before","negative","positive_after").contains(args[1]) ||
          !(args[2].equals("none") || args[2].matches("[0-9a-f]{64}"))) throw new IllegalArgumentException();
      kind=args[0];phase=args[1];InetAddress backend=backendAddress(args[3]);
      if (Runtime.version().feature()!=21 || !System.getProperty("java.version").equals("21.0.12")) throw new IllegalArgumentException();
      var real=certificates(REAL_CA);var unrelated=certificates(WRONG_CA);
      if (unrelated.size()!=1 || unrelated.get(0).getBasicConstraints()<0) throw new IllegalArgumentException();
      unrelated.get(0).checkValidity();unrelated.get(0).verify(unrelated.get(0).getPublicKey());
      for (var c:real) if (Arrays.equals(c.getEncoded(),unrelated.get(0).getEncoded())) throw new IllegalArgumentException();
      boolean negative=phase.equals("negative");
      String verifyHost=kind.equals("KHOST") && negative ? BAD_HOST : HOST;
      manager=trust(kind.equals("KCA") && negative ? WRONG_CA : REAL_CA,verifyHost);
      SSLContext ctx=SSLContext.getInstance("TLS");ctx.init(null,new TrustManager[]{manager},null);
      try (Socket raw=new Socket()) {
        connections=1;peerIp=connectPinned(raw,backend,9093);
        try (SSLSocket socket=(SSLSocket)ctx.getSocketFactory().createSocket(raw,verifyHost,9093,true)) {
          configureSocket(socket);
          outcome=observeSocket(socket,manager);
        }
      }
    } catch (SSLHandshakeException e) {
      outcome=classifyHandshake(e,manager,kind,phase);
    } catch (SocketTimeoutException e) {outcome="TIMEOUT_INCONCLUSIVE";}
    catch (Exception e) {outcome="LOCAL_OR_TRANSPORT_INCONCLUSIVE";}
    if (manager!=null && !args[2].equals("none") && !leafMatches(args[2],manager.leaf)) outcome="PEER_CERT_CHANGED_INCONCLUSIVE";
    code=outcome.equals("TLS_OK")?0:List.of("PKIX_CHAIN_REJECTED","ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN").contains(outcome)?20:21;
    System.out.println("{\"schema\":\"kaas-r3-tls-phase/v1\",\"phase\":\""+phase+"\",\"outcome\":\""+outcome+
        "\",\"leaf_sha256\":\""+(manager==null?"none":manager.leaf)+"\",\"connections\":"+connections+
        ",\"peer_ip\":\""+peerIp+"\",\"chain_accepted\":"+(manager!=null&&manager.chainAccepted)+",\"kafka_protocol_requests\":0}");
    System.exit(code);
  }
}
