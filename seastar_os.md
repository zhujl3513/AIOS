Seastar is an advanced, open-source C++ framework for high-performance server applications on modern hardware. Seastar is used in [Scylla](http://www.scylladb.com/), a high-performance NoSQL database compatible with Apache Cassandra. Applications using Seastar can run on [Linux](http://kernel.org/) or [OSv](http://osv.io/).

---

## Seastar is the first framework to bring together a set of extreme architectural innovations, including:

- [Shared-nothing design](https://www.seastar.io/shared-nothing): Seastar uses a shared-nothing model that shards all requests onto individual cores.
- [High-performance networking](https://www.seastar.io/networking): Seastar offers a choice of network stack, including conventional Linux networking for ease of development, DPDK for fast user-space networking on Linux, and native networking on OSv.
- [Futures and promises](https://www.seastar.io/futures-promises): An advanced new model for concurrent applications that offers C++ programmers both high performance and the ability to create comprehensible, testable high-quality code.
- [Message passing](https://www.seastar.io/message-passing): A design for sharing information between CPU cores without time-consuming locking

---

## Performance

![image](https://www.seastar.io/images/seastar-httpd-throughput-home.png)

In the above examples, all servers are running on Linux. The stock Memcached is version 1.4.17.

[Details on HTTP performance](https://www.seastar.io/http-performance/) data are also available.