// Rust with no std and no core, because only the compiler was available
// for this target. It supplies its own idea of what a Copy type is.
#![feature(no_core, lang_items, rustc_attrs, decl_macro)]
#![allow(internal_features)]
#![no_core]
#![no_main]

#[lang = "pointee_sized"] pub trait PointeeSized {}
#[lang = "meta_sized"] pub trait MetaSized: PointeeSized {}
#[lang = "sized"] pub trait Sized: MetaSized {}
#[lang = "copy"] pub trait Copy {}
#[lang = "sync"] pub trait Sync {}
impl Sync for [u8; 14] {}
impl Copy for [u8; 14] {}
impl Copy for i32 {}
impl Copy for usize {}
impl<T: PointeeSized> Copy for *const T {}
impl<T: PointeeSized> Copy for *mut T {}

#[lang = "drop_in_place"]
#[allow(unconditional_recursion)]
unsafe fn drop_in_place<T: PointeeSized>(p: *mut T) { unsafe { drop_in_place(p) } }

unsafe extern "C" {
    fn write(fd: i32, buf: *const u8, n: usize) -> isize;
}

static MSG: [u8; 14] = *b"Hello, world!\n";

#[unsafe(no_mangle)]
pub unsafe extern "C" fn main() -> i32 {
    unsafe { write(1, &raw const MSG as *const u8, 14); }
    0
}
