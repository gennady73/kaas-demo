import java.io.*;
import java.lang.management.ManagementFactory;
import java.lang.reflect.*;
import java.net.*;
import java.nio.file.*;
import java.nio.file.attribute.FileTime;
import java.util.*;
import java.util.jar.*;
import javax.management.*;

/** Local DynamicMBeans only. No HTTP server, agent attachment, Kafka classes or remote JMX. */
public final class ExporterFixtureRunner {
    static ClassLoader loader;
    static String prefix;
    static Class<?> collectorClass, registryClass;
    static final MBeanServer server=ManagementFactory.getPlatformMBeanServer();
    static final List<ObjectName> registered=new ArrayList<>();
    static Class<?> cls(String n)throws Exception{return loader.loadClass(prefix+n);}
    static Object call(Object o,String name)throws Exception{return o.getClass().getMethod(name).invoke(o);}
    @SuppressWarnings("unchecked")
    static Map<String,Object> readYaml(Path p)throws Exception{
        Object y=cls("org.yaml.snakeyaml.Yaml").getConstructor().newInstance();
        try(InputStream in=Files.newInputStream(p)){return (Map<String,Object>)y.getClass().getMethod("load",InputStream.class).invoke(y,in);}
    }
    static final class Fixture implements DynamicMBean {
        final Map<String,Object> attrs;
        Fixture(Map<String,Object> attrs){this.attrs=attrs;}
        public Object getAttribute(String n)throws AttributeNotFoundException{
            if(!attrs.containsKey(n))throw new AttributeNotFoundException(n);
            Object x=attrs.get(n);return x instanceof Number?((Number)x).doubleValue():Double.valueOf(x.toString());
        }
        public AttributeList getAttributes(String[] names){AttributeList a=new AttributeList();for(String n:names)try{a.add(new Attribute(n,getAttribute(n)));}catch(Exception e){throw new IllegalArgumentException(e);}return a;}
        public void setAttribute(Attribute a)throws AttributeNotFoundException{throw new AttributeNotFoundException();}
        public AttributeList setAttributes(AttributeList a){throw new UnsupportedOperationException();}
        public Object invoke(String n,Object[] a,String[] s){throw new UnsupportedOperationException();}
        public MBeanInfo getMBeanInfo(){MBeanAttributeInfo[] a=attrs.keySet().stream().map(n->new MBeanAttributeInfo(n,"java.lang.Double",n,true,false,false)).toArray(MBeanAttributeInfo[]::new);return new MBeanInfo(getClass().getName(),"Offline fixture",a,null,null,null);}
    }
    @SuppressWarnings("unchecked")
    static void beans(List<Object> input)throws Exception{
        for(Object x:input){Map<String,Object>b=(Map<String,Object>)x;ObjectName n=new ObjectName(b.get("object_name").toString());server.registerMBean(new Fixture((Map<String,Object>)b.get("attributes")),n);registered.add(n);}
    }
    static void clear()throws Exception{for(ObjectName n:registered)if(server.isRegistered(n))server.unregisterMBean(n);registered.clear();}
    static Object register(Object collector)throws Exception{Object registry=registryClass.getConstructor().newInstance();collectorClass.getMethod("register",registryClass).invoke(collector,registry);return registry;}
    static boolean relevant(String n){return n.startsWith("kaas_kafka_quota_")||n.startsWith("kafka_server_replicamanager_")||n.startsWith("kafka_controller_kafkacontroller_");}
    static List<Map<String,Object>> scrape(Object registry,boolean self)throws Exception{
        Object snapshots=call(registry,"scrape");List<Map<String,Object>> out=new ArrayList<>();
        for(Object metric:(Iterable<?>)snapshots){String name=call(call(metric,"getMetadata"),"getName").toString();if(!relevant(name)&&!(self&&name.startsWith("jmx_")))continue;
            for(Object point:(List<?>)call(metric,"getDataPoints")){
                Object labels=call(point,"getLabels");int size=((Number)call(labels,"size")).intValue();Map<String,String> values=new TreeMap<>();
                for(int i=0;i<size;i++)values.put(labels.getClass().getMethod("getName",int.class).invoke(labels,i).toString(),labels.getClass().getMethod("getValue",int.class).invoke(labels,i).toString());
                double value=((Number)call(point,"getValue")).doubleValue();Map<String,Object>row=new LinkedHashMap<>();row.put("name",name);row.put("labels",values);row.put("value",Double.isFinite(value)?value:Double.toString(value));row.put("type",metric.getClass().getSimpleName());out.add(row);
            }
        }
        out.sort(Comparator.comparing(o->o.get("name").toString()+o.get("labels")));return out;
    }
    static List<Map<String,Object>> relevantRows(List<Map<String,Object>> rows){return rows.stream().filter(x->relevant(x.get("name").toString())).toList();}
    static List<Map<String,Object>> errors(List<Map<String,Object>>rows){return rows.stream().filter(x->x.get("name").equals("jmx_scrape_error")).toList();}
    static Map<String,Object> counters(Object collector)throws Exception{
        Map<String,Object> values=new LinkedHashMap<>();
        for(String name:List.of("configReloadSuccess","configReloadFailure")){Field field=collectorClass.getDeclaredField(name);field.setAccessible(true);Object counter=field.get(collector);values.put(name,call(counter,"get"));}
        return values;
    }
    static void replace(Path p,String content,long t)throws Exception{Files.writeString(p,content);Files.setLastModifiedTime(p,FileTime.fromMillis(t));}
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception{
        if(args.length!=5)throw new IllegalArgumentException("jar fixtures candidate baseline output");
        Path jar=Path.of(args[0]);String suffix="io/prometheus/jmx/JmxCollector.class";String entry;
        try(JarFile j=new JarFile(jar.toFile())){entry=j.stream().map(JarEntry::getName).filter(n->n.endsWith(suffix)).findFirst().orElseThrow();}
        prefix=entry.substring(0,entry.length()-suffix.length()).replace('/','.');
        try(URLClassLoader cl=new URLClassLoader(new URL[]{jar.toUri().toURL()},ClassLoader.getPlatformClassLoader())){
            loader=cl;collectorClass=cls("io.prometheus.jmx.JmxCollector");registryClass=cls("io.prometheus.metrics.model.registry.PrometheusRegistry");
            Map<String,Object> f=readYaml(Path.of(args[1]));String candidate=Files.readString(Path.of(args[2])),baseline=Files.readString(Path.of(args[3]));List<Map<String,Object>> results=new ArrayList<>();
            for(Object x:(List<?>)f.get("cases")){
                Map<String,Object> c=(Map<String,Object>)x;Map<String,Object>row=new LinkedHashMap<>();row.put("id",c.get("id"));
                try{beans((List<Object>)c.get("beans"));Object collector=collectorClass.getConstructor(String.class).newInstance(candidate);Object registry=register(collector);List<Map<String,Object>> points=scrape(registry,true);row.put("samples",relevantRows(points));row.put("scrape_errors",errors(points));}
                finally{clear();}results.add(row);
            }
            Map<String,Object>reload=new LinkedHashMap<>();Path file=Files.createTempFile("kaas-offline-metrics-",".yml");
            try{
                beans((List<Object>)f.get("reload_beans"));long t=System.currentTimeMillis()+1000;replace(file,baseline,t);Object collector=collectorClass.getConstructor(File.class).newInstance(file.toFile());Object registry=register(collector);
                reload.put("baseline",scrape(registry,true));reload.put("baseline_counters",counters(collector));replace(file,candidate,t+2000);reload.put("candidate",scrape(registry,true));reload.put("candidate_counters",counters(collector));
                replace(file,"rules:\n- pattern: '['\n  name: invalid_fixture\n  type: GAUGE\n",t+4000);reload.put("invalid_reload",scrape(registry,true));reload.put("invalid_reload_counters",counters(collector));
                replace(file,baseline,t+6000);reload.put("rollback",scrape(registry,true));reload.put("rollback_counters",counters(collector));
            }finally{clear();Files.deleteIfExists(file);}
            Map<String,Object>out=new LinkedHashMap<>();out.put("cases",results);out.put("reload",reload);out.put("network_servers_started",0);out.put("remote_jmx_connections",0);out.put("kafka_clients",0);out.put("runtime",System.getProperty("java.runtime.version"));Files.writeString(Path.of(args[4]),json(out)+"\n");
        }
    }
    static String json(Object x){
        if(x==null)return "null";if(x instanceof Number||x instanceof Boolean)return x.toString();
        if(x instanceof Map<?,?>m){List<String>a=new ArrayList<>();for(var e:m.entrySet())a.add(json(e.getKey().toString())+":"+json(e.getValue()));return "{"+String.join(",",a)+"}";}
        if(x instanceof Collection<?>c)return "["+String.join(",",c.stream().map(ExporterFixtureRunner::json).toList())+"]";
        String s=x.toString().replace("\\","\\\\").replace("\"","\\\"").replace("\n","\\n").replace("\r","\\r").replace("\t","\\t");return "\""+s+"\"";
    }
}
