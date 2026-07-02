This blog series creates a small operating system in the [Rust programming language](https://www.rust-lang.org/). Each post is a small tutorial and includes all needed code, so you can follow along if you like. The source code is also available in the corresponding [Github repository](https://github.com/phil-opp/blog_os).

Latest post: **[Async/Await](https://os.phil-opp.com/async-await/)**

The first step in creating our own operating system kernel is to create a Rust executable that does not link the standard library. This makes it possible to run Rust code on the [bare metal](https://en.wikipedia.org/wiki/Bare_machine) without an underlying operating system.

[*read more »*](https://os.phil-opp.com/freestanding-rust-binary/)

In this post, we create a minimal 64-bit Rust kernel for the x86 architecture. We build upon the [freestanding Rust binary](https://os.phil-opp.com/freestanding-rust-binary/) from the previous post to create a bootable disk image that prints something to the screen.

[*read more »*](https://os.phil-opp.com/minimal-rust-kernel/)

The [VGA text mode](https://en.wikipedia.org/wiki/VGA-compatible_text_mode) is a simple way to print text to the screen. In this post, we create an interface that makes its usage safe and simple by encapsulating all unsafety in a separate module. We also implement support for Rust’s [formatting macros](https://doc.rust-lang.org/std/fmt/#related-macros).

[*read more »*](https://os.phil-opp.com/vga-text-mode/)

This post explores unit and integration testing in `no_std` executables. We will use Rust’s support for custom test frameworks to execute test functions inside our kernel. To report the results out of QEMU, we will use different features of QEMU and the `bootimage` tool.

[*read more »*](https://os.phil-opp.com/testing/)

Interrupts

CPU exceptions occur in various erroneous situations, for example, when accessing an invalid memory address or when dividing by zero. To react to them, we have to set up an *interrupt descriptor table* that provides handler functions. At the end of this post, our kernel will be able to catch [breakpoint exceptions](https://wiki.osdev.org/Exceptions#Breakpoint) and resume normal execution afterward.

[*read more »*](https://os.phil-opp.com/cpu-exceptions/)

This post explores the double fault exception in detail, which occurs when the CPU fails to invoke an exception handler. By handling this exception, we avoid fatal *triple faults* that cause a system reset. To prevent triple faults in all cases, we also set up an *Interrupt Stack Table* to catch double faults on a separate kernel stack.

[*read more »*](https://os.phil-opp.com/double-fault-exceptions/)

In this post, we set up the programmable interrupt controller to correctly forward hardware interrupts to the CPU. To handle these interrupts, we add new entries to our interrupt descriptor table, just like we did for our exception handlers. We will learn how to get periodic timer interrupts and how to get input from the keyboard.

[*read more »*](https://os.phil-opp.com/hardware-interrupts/)

Memory Management

This post introduces *paging*, a very common memory management scheme that we will also use for our operating system. It explains why memory isolation is needed, how *segmentation* works, what *virtual memory* is, and how paging solves memory fragmentation issues. It also explores the layout of multilevel page tables on the x86\_64 architecture.

[*read more »*](https://os.phil-opp.com/paging-introduction/)

This post shows how to implement paging support in our kernel. It first explores different techniques to make the physical page table frames accessible to the kernel and discusses their respective advantages and drawbacks. It then implements an address translation function and a function to create a new mapping.

[*read more »*](https://os.phil-opp.com/paging-implementation/)

This post adds support for heap allocation to our kernel. First, it gives an introduction to dynamic memory and shows how the borrow checker prevents common allocation errors. It then implements the basic allocation interface of Rust, creates a heap memory region, and sets up an allocator crate. At the end of this post, all the allocation and collection types of the built-in `alloc` crate will be available to our kernel.

[*read more »*](https://os.phil-opp.com/heap-allocation/)

This post explains how to implement heap allocators from scratch. It presents and discusses different allocator designs, including bump allocation, linked list allocation, and fixed-size block allocation. For each of the three designs, we will create a basic implementation that can be used for our kernel.

[*read more »*](https://os.phil-opp.com/allocator-designs/)

Multitasking

In this post, we explore *cooperative multitasking* and the *async/await* feature of Rust. We take a detailed look at how async/await works in Rust, including the design of the `Future` trait, the state machine transformation, and *pinning*. We then add basic support for async/await to our kernel by creating an asynchronous keyboard task and a basic executor.

[*read more »*](https://os.phil-opp.com/async-await/)

---

## Status Updates

These posts give a regular overview of the most important changes to the blog and the tools and libraries behind the scenes.

- **[This Month in Rust OSDev (May 2026)](https://rust-osdev.com/this-month/2026-05/)**
- **[This Month in Rust OSDev (April 2026)](https://rust-osdev.com/this-month/2026-04/)**
- **[This Month in Rust OSDev (March 2026)](https://rust-osdev.com/this-month/2026-03/)**
- **[This Month in Rust OSDev (February 2026)](https://rust-osdev.com/this-month/2026-02/)**
- **[This Month in Rust OSDev (January 2026)](https://rust-osdev.com/this-month/2026-01/)**
- [*view all »*](https://os.phil-opp.com/status-update/)

You are currently viewing the second edition of “Writing an OS in Rust”. The first edition is very different in many aspects, for example it builds upon the GRUB bootloader instead of using the \`bootloader\` crate. In case you're interested in it, it is still available. Note that the first edition is no longer updated and might contain outdated information. [*read the first edition »*](https://os.phil-opp.com/edition-1)

## Support Me

Creating and maintaining this blog and the associated libraries is a lot of work, but I really enjoy doing it. By supporting me, you allow me to invest more time in new content, new features, and continuous maintenance. The best way to support me is to [*sponsor me on GitHub*](https://github.com/sponsors/phil-opp). Thank you!