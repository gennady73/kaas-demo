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
        raw.connect(new InetSocketAddress("127.0.0.1",server.getLocalPort()),2000);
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
    System.out.println("TOTAL "+passed);
  }
}
