// Metadata-only AUTH candidate. Compilation does not authorize execution.
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.InputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyStore;
import java.security.cert.CertificateFactory;
import java.util.Arrays;
import java.util.List;
import javax.net.ssl.SSLContext;
import javax.net.ssl.SSLException;
import javax.net.ssl.SSLParameters;
import javax.net.ssl.SSLSocket;
import javax.net.ssl.TrustManagerFactory;
import javax.security.auth.callback.NameCallback;
import javax.security.auth.callback.PasswordCallback;
import javax.security.auth.callback.UnsupportedCallbackException;
import javax.security.sasl.SaslException;
import org.apache.kafka.common.message.MetadataRequestData;
import org.apache.kafka.common.message.SaslAuthenticateRequestData;
import org.apache.kafka.common.message.SaslHandshakeRequestData;
import org.apache.kafka.common.protocol.Errors;
import org.apache.kafka.common.requests.AbstractRequest;
import org.apache.kafka.common.requests.AbstractResponse;
import org.apache.kafka.common.requests.MetadataRequest;
import org.apache.kafka.common.requests.MetadataResponse;
import org.apache.kafka.common.requests.RequestHeader;
import org.apache.kafka.common.requests.SaslAuthenticateRequest;
import org.apache.kafka.common.requests.SaslAuthenticateResponse;
import org.apache.kafka.common.requests.SaslHandshakeRequest;
import org.apache.kafka.common.requests.SaslHandshakeResponse;
import org.apache.kafka.common.security.scram.internals.ScramMechanism;
import org.apache.kafka.common.security.scram.internals.ScramMessages.ServerFirstMessage;
import org.apache.kafka.common.security.scram.internals.ScramSaslClient;
import org.apache.kafka.common.utils.AppInfoParser;

class KafkaAuthorizationProbe {
  static final String HOST = "kaas-dev-kafka-bootstrap.kaas-kafka.svc";
  static final String PRINCIPAL = "kaas-sbx-a-producer";
  static final String TOPIC = "kaas-sbx-a-events";
  static final String MECHANISM = "SCRAM-SHA-512";
  static final Path CA = Path.of("/credentials/cluster-ca/ca.crt");
  static final int MAX_FRAME = 1048576;

  static final class InvalidProtocol extends Exception {
    private static final long serialVersionUID = 1L;
  }
  static String quote(String s) {
    return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
  }
  static SSLContext trustContext() throws Exception { return trustContext(CA); }
  static SSLContext trustContext(Path ca) throws Exception {
    KeyStore trust = KeyStore.getInstance(KeyStore.getDefaultType());
    trust.load(null, null);
    int count = 0;
    try (InputStream input = Files.newInputStream(ca)) {
      for (java.security.cert.Certificate certificate : CertificateFactory.getInstance("X.509").generateCertificates(input))
        trust.setCertificateEntry("ca-" + count++, certificate);
    }
    if (count == 0) throw new InvalidProtocol();
    TrustManagerFactory managers = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
    managers.init(trust);
    SSLContext context = SSLContext.getInstance("TLS");
    context.init(null, managers.getTrustManagers(), null);
    return context;
  }
  static final class Wire {
    final DataInputStream input;
    final DataOutputStream output;
    int correlation = 0;
    Wire(SSLSocket socket) throws Exception {
      input = new DataInputStream(socket.getInputStream());
      output = new DataOutputStream(socket.getOutputStream());
    }
    AbstractResponse exchange(AbstractRequest request) throws Exception {
      if (++correlation > 5) throw new InvalidProtocol();
      RequestHeader header = new RequestHeader(request.apiKey(), request.version(), "kaas-r3-read-only-authz", correlation);
      ByteBuffer encoded = request.serializeWithHeader(header);
      if (encoded.remaining() <= 0 || encoded.remaining() > MAX_FRAME) throw new InvalidProtocol();
      byte[] body = new byte[encoded.remaining()];
      encoded.get(body);
      try {
        output.writeInt(body.length);
        output.write(body);
        output.flush();
      } finally { Arrays.fill(body, (byte) 0); }
      int size = input.readInt();
      if (size < 4 || size > MAX_FRAME) throw new InvalidProtocol();
      byte[] response = input.readNBytes(size);
      if (response.length != size) throw new InvalidProtocol();
      try {
        ByteBuffer buffer = ByteBuffer.wrap(response);
        // Pinned SDK verifies response correlation against this exact request.
        AbstractResponse parsed = AbstractResponse.parseResponse(buffer, header);
        if (buffer.hasRemaining()) throw new InvalidProtocol();
        return parsed;
      } finally { Arrays.fill(response, (byte) 0); }
    }
    SaslAuthenticateResponse authenticate(byte[] token) throws Exception {
      if (token == null || token.length > 16384) throw new InvalidProtocol();
      try {
        return (SaslAuthenticateResponse) exchange(new SaslAuthenticateRequest(
            new SaslAuthenticateRequestData().setAuthBytes(token), (short) 1));
      } finally { Arrays.fill(token, (byte) 0); }
    }
  }
  static final String FOREIGN_TOPIC = "kaas-sbx-b-events";
  static final String OBSERVER = "kaas-r3-config-observer";
  static String peer = "none";
  static int rpcStarted = 0;

  static String metadata(Wire wire, String target, boolean foreign) throws Exception {
    MetadataResponse metadata = (MetadataResponse) wire.exchange(new MetadataRequest(
        new MetadataRequestData().setTopics(MetadataRequest.convertToMetadataRequestTopic(List.of(target)))
            .setAllowAutoTopicCreation(false), (short) 4));
    if (metadata.data().topics().size() != 1) return "METADATA_MISMATCH";
    var topic = metadata.data().topics().iterator().next();
    // Bind the error to the literal requested resource before classifying denial.
    if (!target.equals(topic.name())) return "METADATA_MISMATCH";
    if (topic.errorCode() == Errors.TOPIC_AUTHORIZATION_FAILED.code())
      return foreign ? "FOREIGN_DESCRIBE_DENIED" : "OTHER_AUTHORIZATION_FAILURE";
    if (topic.errorCode() != 0 || topic.partitions().isEmpty()) return "METADATA_MISMATCH";
    for (var partition : topic.partitions())
      if (partition.errorCode() != 0 || partition.leaderId() < 0) return "METADATA_MISMATCH";
    return foreign ? "FOREIGN_DESCRIBE_ALLOWED" : "OWN_METADATA_OK";
  }
  static String configs(Wire wire) throws Exception {
    var resource = new org.apache.kafka.common.message.DescribeConfigsRequestData.DescribeConfigsResource()
        .setResourceType((byte) 2).setResourceName(TOPIC).setConfigurationKeys(List.of("retention.ms"));
    var data = new org.apache.kafka.common.message.DescribeConfigsRequestData()
        .setResources(List.of(resource)).setIncludeSynonyms(false).setIncludeDocumentation(false);
    // This pinned SDK supports DescribeConfigs v1+, not v0. No dynamic negotiation/retry.
    var response = (org.apache.kafka.common.requests.DescribeConfigsResponse) wire.exchange(
        new org.apache.kafka.common.requests.DescribeConfigsRequest(data, (short) 1));
    if (response.data().results().size() != 1) return "CONFIG_RESPONSE_MISMATCH";
    var result = response.data().results().get(0);
    if (result.resourceType() != 2 || !TOPIC.equals(result.resourceName())) return "CONFIG_RESPONSE_MISMATCH";
    if (result.errorCode() == Errors.TOPIC_AUTHORIZATION_FAILED.code()) return "DESCRIBE_CONFIGS_DENIED";
    if (result.errorCode() != 0 || result.configs().size() != 1) return "CONFIG_RESPONSE_MISMATCH";
    var config = result.configs().get(0);
    if (!"retention.ms".equals(config.name()) || config.isSensitive() || config.value() == null)
      return "CONFIG_RESPONSE_MISMATCH";
    // No configuration value, message, credential, exception or object.toString is exported.
    return "DESCRIBE_CONFIGS_OK";
  }
  static String observe(char[] password, String kind, String phase, String role, String address) throws Exception {
    SSLContext context = trustContext();
    try (Socket raw = new Socket()) {
      // Four numeric octets only; no DNS fallback. Supervisor binds fresh Ready Pod UID/IP.
      String[] parts = address.split("\\.", -1);
      if (parts.length != 4) throw new IllegalArgumentException();
      byte[] octets = new byte[4];
      for (int i = 0; i < 4; i++) {
        if (!parts[i].matches("0|[1-9][0-9]{0,2}")) throw new IllegalArgumentException();
        int value = Integer.parseInt(parts[i]);
        if (value > 255) throw new IllegalArgumentException();
        octets[i] = (byte) value;
      }
      int a = Byte.toUnsignedInt(octets[0]), b = Byte.toUnsignedInt(octets[1]);
      if (!(a == 10 || (a == 172 && b >= 16 && b <= 31) || (a == 192 && b == 168)))
        throw new IllegalArgumentException();
      raw.connect(new InetSocketAddress(java.net.InetAddress.getByAddress(octets), 9093), 5000);
      peer = raw.getInetAddress().getHostAddress();
      try (SSLSocket socket = (SSLSocket) context.getSocketFactory().createSocket(raw, HOST, 9093, true)) {
        return observeSocket(socket, password, kind, phase, role);
      }
    }
  }
  static String observeSocket(SSLSocket socket, char[] password, String kind, String phase, String role) throws Exception {
    String principal = role.equals("observer") ? OBSERVER : PRINCIPAL;
    ScramSaslClient scram = new ScramSaslClient(ScramMechanism.SCRAM_SHA_512, callbacks -> {
      for (javax.security.auth.callback.Callback callback : callbacks) {
        if (callback instanceof NameCallback) ((NameCallback) callback).setName(principal);
        else if (callback instanceof PasswordCallback) ((PasswordCallback) callback).setPassword(password);
        else throw new UnsupportedCallbackException(callback);
      }
    });
    Wire wire = null;
    try {
      socket.setSoTimeout(5000);
      SSLParameters parameters = socket.getSSLParameters();
      parameters.setEndpointIdentificationAlgorithm("HTTPS"); socket.setSSLParameters(parameters);
      socket.startHandshake();
      wire = new Wire(socket);
      SaslHandshakeResponse handshake = (SaslHandshakeResponse) wire.exchange(new SaslHandshakeRequest(
          new SaslHandshakeRequestData().setMechanism(MECHANISM), (short) 1));
      if (handshake.error() != Errors.NONE || !handshake.enabledMechanisms().contains(MECHANISM)) return "OTHER_AUTHENTICATION_FAILURE";
      SaslAuthenticateResponse first = wire.authenticate(scram.evaluateChallenge(new byte[0]));
      if (first.error() != Errors.NONE) return "OTHER_AUTHENTICATION_FAILURE";
      byte[] challenge = first.saslAuthBytes();
      if (challenge == null || challenge.length == 0 || challenge.length > 16384) throw new InvalidProtocol();
      int iterations = new ServerFirstMessage(challenge).iterations();
      if (iterations < 4096 || iterations > 65536) throw new InvalidProtocol();
      SaslAuthenticateResponse last = wire.authenticate(scram.evaluateChallenge(challenge));
      if (last.error() != Errors.NONE) return "OTHER_AUTHENTICATION_FAILURE";
      byte[] proof = last.saslAuthBytes();
      if (proof == null || proof.length == 0 || proof.length > 16384) throw new InvalidProtocol();
      scram.evaluateChallenge(proof);
      if (!scram.isComplete()) throw new InvalidProtocol();
      if (kind.equals("META")) return metadata(wire, phase.equals("negative") ? FOREIGN_TOPIC : TOPIC, phase.equals("negative"));
      if (role.equals("tenant") && !metadata(wire, TOPIC, false).equals("OWN_METADATA_OK")) return "OWN_CONTROL_FAILED";
      return configs(wire);
    } finally {
      if (wire != null) rpcStarted = wire.correlation;
      scram.dispose();
    }
  }
  static String safeOutcome(Throwable error) {
    if (error instanceof IllegalArgumentException) return "INPUT_INVALID";
    if (error instanceof SSLException) return "TLS_FAILURE";
    if (error instanceof SocketTimeoutException) return "TIMEOUT";
    if (error instanceof SaslException) return "OTHER_AUTHENTICATION_FAILURE";
    return "UNCLASSIFIED_FAILURE";
  }
  public static void main(String[] args) {
    String kind = "invalid", phase = "invalid", outcome = "INPUT_INVALID";
    int code = 21; char[] password = null;
    try {
      if (args.length != 5 || !List.of("META", "ADMIN").contains(args[0]) ||
          !List.of("positive_before", "negative", "positive_after").contains(args[1])) throw new IllegalArgumentException();
      kind = args[0]; phase = args[1]; String role = args[2];
      String expectedRole = kind.equals("ADMIN") && !phase.equals("negative") ? "observer" : "tenant";
      if (!expectedRole.equals(role) || !"4.2.1.redhat-00003".equals(args[3]) || !args[3].equals(AppInfoParser.getVersion()))
        throw new IllegalArgumentException();
      byte[] supplied;
      try (InputStream input = System.in) { supplied = input.readNBytes(4097); }
      try {
        if (supplied.length == 0 || supplied.length > 4096) throw new IllegalArgumentException();
        for (byte value : supplied) if (value == 0 || value == 10 || value == 13) throw new IllegalArgumentException();
        password = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(supplied)).toString().toCharArray();
      } finally { Arrays.fill(supplied, (byte) 0); }
      outcome = observe(password, kind, phase, role, args[4]);
      code = List.of("OWN_METADATA_OK", "DESCRIBE_CONFIGS_OK", "FOREIGN_DESCRIBE_ALLOWED").contains(outcome) ? 0 :
          (List.of("FOREIGN_DESCRIBE_DENIED", "DESCRIBE_CONFIGS_DENIED").contains(outcome) ? 20 : 21);
    } catch (Throwable error) { outcome = safeOutcome(error);
    } finally { if (password != null) Arrays.fill(password, '\0'); }
    System.out.println("{\"schema\":\"kaas-r3-authz-phase/v1\",\"case\":" + quote(kind) + ",\"phase\":" + quote(phase)
        + ",\"outcome\":" + quote(outcome) + ",\"peer_ip\":" + quote(peer) + ",\"rpc_start_attempts\":" + rpcStarted
        + ",\"topic_value_bytes\":0}");
    System.exit(code);
  }
}
