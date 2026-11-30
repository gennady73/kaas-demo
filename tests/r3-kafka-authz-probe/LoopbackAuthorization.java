// Fixture-only loopback seam; never mounted in a runtime Job.
import java.net.Socket;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import javax.net.ssl.SSLSocket;
class LoopbackAuthorization {
 public static void main(String[] args) throws Exception {
  String result;byte[] input=System.in.readNBytes(4097);char[] password=new String(input,StandardCharsets.UTF_8).toCharArray();java.util.Arrays.fill(input,(byte)0);
  try(Socket raw=new Socket("127.0.0.1",Integer.parseInt(args[0]));SSLSocket tls=(SSLSocket)KafkaAuthorizationProbe.trustContext(Path.of(args[1])).getSocketFactory().createSocket(raw,KafkaAuthorizationProbe.HOST,Integer.parseInt(args[0]),true)) {
   result=KafkaAuthorizationProbe.observeSocket(tls,password,args[2],args[3],args[4]);
  }catch(Throwable error){result=KafkaAuthorizationProbe.safeOutcome(error);}
  finally{java.util.Arrays.fill(password,'\0');}
  System.out.println(result+":"+KafkaAuthorizationProbe.rpcStarted);
 }
}
