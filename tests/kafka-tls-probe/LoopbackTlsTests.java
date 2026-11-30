// Test-only: bind/connect literal127.0.0.1:ephemeral. Never invoke probe main.
import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;
import javax.net.ssl.*;

class LoopbackTlsTests {
  static Path dir;
  static int passed=0;
  static void check(String name,boolean ok) {
    if (!ok) throw new AssertionError(name);
    passed++;System.out.println("PASS "+name);
  }
  static final class RejectingTrust extends X509ExtendedTrustManager {
    final X509ExtendedTrustManager delegate;final boolean algorithm;
    RejectingTrust(X509ExtendedTrustManager d,boolean a){delegate=d;algorithm=a;}
    public void checkServerTrusted(X509Certificate[] c,String a) throws CertificateException {delegate.checkServerTrusted(c,a);}
    public void checkServerTrusted(X509Certificate[] c,String a,Socket s) throws CertificateException {
      if (algorithm) throw new CertificateException(new CertPathValidatorException("fixture",null,null,-1,CertPathValidatorException.BasicReason.ALGORITHM_CONSTRAINED));
      throw new CertificateException("No subject alternative DNS name matching synthetic-canary");
    }
    public void checkServerTrusted(X509Certificate[] c,String a,SSLEngine e) throws CertificateException {throw new CertificateException();}
    public void checkClientTrusted(X509Certificate[] c,String a) throws CertificateException {throw new CertificateException();}
    public void checkClientTrusted(X509Certificate[] c,String a,Socket s) throws CertificateException {throw new CertificateException();}
    public void checkClientTrusted(X509Certificate[] c,String a,SSLEngine e) throws CertificateException {throw new CertificateException();}
    public X509Certificate[] getAcceptedIssuers(){return delegate.getAcceptedIssuers();}
  }
  static final class Observed {
    String outcome;TlsBoundaryProbe.ObservingTrust trust;SSLHandshakeException failure;
  }
  static Observed attempt(String cert,String ca,String host,String kind,String phase,int reject) throws Exception {
    KeyStore ks=KeyStore.getInstance("PKCS12");
    try(InputStream input=Files.newInputStream(dir.resolve(cert+".p12"))){ks.load(input,"offline-fixture-only".toCharArray());}
    KeyManagerFactory km=KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());km.init(ks,"offline-fixture-only".toCharArray());
    SSLContext serverContext=SSLContext.getInstance("TLS");serverContext.init(km.getKeyManagers(),null,null);
    java.util.concurrent.atomic.AtomicBoolean serverSniEmpty=new java.util.concurrent.atomic.AtomicBoolean(true);
    Observed result=new Observed();result.trust=TlsBoundaryProbe.trust(dir.resolve(ca),host);
    if(reject!=0)result.trust=new TlsBoundaryProbe.ObservingTrust(new RejectingTrust(result.trust.delegate,reject==1),host);
    SSLContext clientContext=SSLContext.getInstance("TLS");clientContext.init(null,new TrustManager[]{result.trust},null);
    try(SSLServerSocket server=(SSLServerSocket)serverContext.getServerSocketFactory().createServerSocket(0,1,InetAddress.getByName("127.0.0.1"))){
      server.setSoTimeout(5000);
      Thread thread=new Thread(()->{try(SSLSocket sock=(SSLSocket)server.accept()){sock.setSoTimeout(5000);sock.startHandshake();if(sock.getSession() instanceof ExtendedSSLSession && !((ExtendedSSLSession)sock.getSession()).getRequestedServerNames().isEmpty())serverSniEmpty.set(false);}catch(Exception expected){}});
      thread.setDaemon(true);thread.start();
      try(Socket raw=new Socket()) {
        if(!TlsBoundaryProbe.connectPinned(raw,InetAddress.getByName("127.0.0.1"),server.getLocalPort()).equals("127.0.0.1"))throw new AssertionError("peer_IP_not_recorded");
        try(SSLSocket client=(SSLSocket)clientContext.getSocketFactory().createSocket(raw,host,server.getLocalPort(),true)) {
          TlsBoundaryProbe.configureSocket(client);
          if(!"HTTPS".equals(client.getSSLParameters().getEndpointIdentificationAlgorithm()) || !client.getSSLParameters().getServerNames().isEmpty())throw new AssertionError("socket_contract");
          result.outcome=TlsBoundaryProbe.observeSocket(client,result.trust);
        }
      } catch(SSLHandshakeException error){result.failure=error;result.outcome=TlsBoundaryProbe.classifyHandshake(error,result.trust,kind,phase);}
      catch(Exception error){result.outcome="LOCAL_INCONCLUSIVE";}
      thread.join(5500);if(thread.isAlive())throw new AssertionError("fixture_server_not_stopped");if(!serverSniEmpty.get())throw new AssertionError("unexpected_fixture_SNI");
    }
    return result;
  }
  static SSLContext fixtureServer(String cert) throws Exception {
    KeyStore ks=KeyStore.getInstance("PKCS12");
    try(InputStream in=Files.newInputStream(dir.resolve(cert+".p12"))){ks.load(in,"offline-fixture-only".toCharArray());}
    KeyManagerFactory km=KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());km.init(ks,"offline-fixture-only".toCharArray());
    SSLContext ctx=SSLContext.getInstance("TLS");ctx.init(km.getKeyManagers(),null,null);return ctx;
  }
  static void fixedSequence(String kind) throws Exception {
    SSLContext ctx=fixtureServer("good");List<String> outcomes=new ArrayList<>(),leaves=new ArrayList<>(),ips=new ArrayList<>();
    try(SSLServerSocket server=(SSLServerSocket)ctx.getServerSocketFactory().createServerSocket(0,3,InetAddress.getByName("127.0.0.1"))){
      server.setSoTimeout(5000);
      Thread thread=new Thread(()->{for(int i=0;i<3;i++){try(SSLSocket sock=(SSLSocket)server.accept()){sock.setSoTimeout(5000);sock.startHandshake();}catch(Exception expected){}}});thread.setDaemon(true);thread.start();
      String expected="none";
      for(String phase:List.of("positive_before","negative","positive_after")){
        boolean negative=phase.equals("negative");String host=kind.equals("KHOST")&&negative?TlsBoundaryProbe.BAD_HOST:TlsBoundaryProbe.HOST;
        var manager=TlsBoundaryProbe.trust(dir.resolve(kind.equals("KCA")&&negative?"wrong-ca.crt":"ca.crt"),host);
        SSLContext clientContext=SSLContext.getInstance("TLS");clientContext.init(null,new TrustManager[]{manager},null);
        try(Socket raw=new Socket()){
          ips.add(TlsBoundaryProbe.connectPinned(raw,InetAddress.getByName("127.0.0.1"),server.getLocalPort()));
          try(SSLSocket client=(SSLSocket)clientContext.getSocketFactory().createSocket(raw,host,server.getLocalPort(),true)){
            TlsBoundaryProbe.configureSocket(client);outcomes.add(TlsBoundaryProbe.observeSocket(client,manager));
          }
        }catch(SSLHandshakeException e){outcomes.add(TlsBoundaryProbe.classifyHandshake(e,manager,kind,phase));}
        if(!TlsBoundaryProbe.leafMatches(expected,manager.leaf))throw new AssertionError("pinned_leaf_guard");expected=manager.leaf;leaves.add(manager.leaf);
      }
      thread.join(5500);if(thread.isAlive())throw new AssertionError("pinned_server_still_live");
    }
    check(kind+"_fixed_backend_pair",outcomes.equals(List.of("TLS_OK",kind.equals("KCA")?"PKIX_CHAIN_REJECTED":"ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN","TLS_OK")));
    check(kind+"_same_numeric_peer_all_phases",ips.equals(List.of("127.0.0.1","127.0.0.1","127.0.0.1")));
    check(kind+"_certificate_guard_retained",new HashSet<>(leaves).size()==1);
  }
  public static void main(String[] args) throws Exception {
    dir=Path.of(args[0]);
    var good=attempt("good","ca.crt",TlsBoundaryProbe.HOST,"KCA","positive_before",0);
    check("correct_CA_and_name_TLS_OK",good.outcome.equals("TLS_OK")&&good.trust.chainAccepted);
    var wrong=attempt("good","wrong-ca.crt",TlsBoundaryProbe.HOST,"KCA","negative",0);
    check("unrelated_CA_typed_PKIX_rejection",wrong.outcome.equals("PKIX_CHAIN_REJECTED")&&wrong.trust.chainRejected&&!wrong.trust.chainAccepted);
    check("wrong_CA_same_leaf_as_control",good.trust.leaf.equals(wrong.trust.leaf));
    var mismatch=attempt("good","ca.crt",TlsBoundaryProbe.BAD_HOST,"KHOST","negative",0);
    check("hostname_rejection_after_valid_chain",mismatch.outcome.equals("ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN")&&mismatch.trust.chainAccepted);
    check("hostname_same_leaf_as_control",good.trust.leaf.equals(mismatch.trust.leaf));
    var after=attempt("good","ca.crt",TlsBoundaryProbe.HOST,"KHOST","positive_after",0);
    check("correct_name_after_TLS_OK",after.outcome.equals("TLS_OK")&&after.trust.leaf.equals(good.trust.leaf));
    check("algorithm_constraint_not_hostname",!attempt("good","ca.crt",TlsBoundaryProbe.BAD_HOST,"KHOST","negative",1).outcome.equals("ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN"));
    check("error_message_spoof_not_hostname",!attempt("good","ca.crt",TlsBoundaryProbe.BAD_HOST,"KHOST","negative",2).outcome.equals("ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN"));
    for(String cert:List.of("expired","no-san","wildcard","contains-bad")){
      var value=attempt(cert,"ca.crt",TlsBoundaryProbe.BAD_HOST,"KHOST","negative",0);
      check(cert+"_not_hostname_PASS",!value.outcome.equals("ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN"));
    }
    check("wrong_CA_in_positive_not_PASS",!TlsBoundaryProbe.classifyHandshake(wrong.failure,wrong.trust,"KCA","positive_before").equals("PKIX_CHAIN_REJECTED"));
    check("wrong_CA_not_hostname",!TlsBoundaryProbe.classifyHandshake(wrong.failure,wrong.trust,"KHOST","negative").equals("ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN"));
    mismatch.failure.addSuppressed(new IOException("synthetic-canary"));
    check("suppressed_close_nonpassing",TlsBoundaryProbe.classifyHandshake(mismatch.failure,mismatch.trust,"KHOST","negative").equals("CLOSE_FAILED_INCONCLUSIVE"));
    check("generic_SSL_nonpassing",TlsBoundaryProbe.classifyHandshake(new SSLHandshakeException("synthetic-canary"),null,"KHOST","negative").equals("TLS_FAILURE_INCONCLUSIVE"));
    check("typed_no_anchor",TlsBoundaryProbe.pkixPathFailure(new CertPathValidatorException("fixture",null,null,-1,PKIXReason.NO_TRUST_ANCHOR)));
    check("expired_path_not_CA_rejection",!TlsBoundaryProbe.pkixPathFailure(new CertPathValidatorException("fixture",null,null,-1,CertPathValidatorException.BasicReason.EXPIRED)));
    check("algorithm_path_not_CA_rejection",!TlsBoundaryProbe.pkixPathFailure(new CertPathValidatorException("fixture",null,null,-1,CertPathValidatorException.BasicReason.ALGORITHM_CONSTRAINED)));
    check("generic_name_text_not_evidence",!TlsBoundaryProbe.nativeDnsMismatch(new CertificateException("No subject alternative DNS name matching synthetic-canary")));
    CertificateException noStack=new CertificateException();noStack.setStackTrace(new StackTraceElement[0]);
    check("empty_stack_fail_closed",!TlsBoundaryProbe.nativeDnsMismatch(noStack));
    try{TlsBoundaryProbe.certificates(dir.resolve("malformed.crt"));throw new AssertionError("malformed_CA_accepted");}catch(CertificateException expected){check("malformed_CA_local_reject",true);}
    var other=attempt("good-other","ca.crt",TlsBoundaryProbe.HOST,"KCA","positive_before",0);
    check("multi_backend_same_DNS_can_pass_TLS",other.outcome.equals("TLS_OK")&&good.outcome.equals("TLS_OK"));
    check("multi_backend_distinct_leaf_reproduced",!other.trust.leaf.equals(good.trust.leaf));
    check("changed_certificate_guard_not_relaxed",!TlsBoundaryProbe.leafMatches(good.trust.leaf,other.trust.leaf));
    check("numeric_private_backend_canonical",TlsBoundaryProbe.backendAddress("10.131.0.19").getHostAddress().equals("10.131.0.19"));
    for(String bad:List.of(TlsBoundaryProbe.HOST,"127.0.0.1","8.8.8.8","169.254.1.1","::1","10.01.0.1","10.0.0.256")){
      boolean rejected=false;try{TlsBoundaryProbe.backendAddress(bad);}catch(Exception expected){rejected=true;}check("reject_backend_"+bad,rejected);
    }
    fixedSequence("KCA");fixedSequence("KHOST");
    System.out.println("TOTAL "+passed);
  }
}
