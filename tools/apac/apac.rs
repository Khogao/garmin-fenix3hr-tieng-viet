// Đoạn mã thêm vào firmware APAC 5.40 (bản Anh–Việt): ghép dấu tách rời, chọn bảng mã, và các phép so với kích thước ổ tệp của máy quốc tế.
#![no_std]
#![no_main]
use core::{arch::global_asm, ptr::read_volatile};
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! { loop {} }

static BANG: [u8; include_bytes!("../../out/apac/bang_dau.bin").len()] = *include_bytes!("../../out/apac/bang_dau.bin");

/// Thay cho lệnh gọi bộ giải mã UTF-8 trong hàm đọc chữ (bản gốc đọc lố khi tin bị cắt giữa một chữ Hàn): đọc một ký tự, rồi ghép các dấu tách rời đứng sau nó. Trả số byte đã đọc.
#[no_mangle]
unsafe extern "C" fn doc(p: *const u8, ra: *mut u32) -> u32 {
    let b = |i: usize| read_volatile(p.add(i)) as u32;
    let tiep = |i: usize| b(i) & 0xC0 == 0x80; // byte nối tiếp hợp lệ; số 0 kết thúc tin thì không
    let b0 = b(0);
    let mut n = 1u32;
    *ra = if b0 < 0x80 { b0 }
        else if b0 >= 0xC2 && b0 < 0xE0 && tiep(1) { n = 2; (b0 & 0x1F) << 6 | b(1) & 0x3F }
        else if b0 & 0xF0 == 0xE0 && tiep(1) && tiep(2) { n = 3; (b0 & 0xF) << 12 | (b(1) & 0x3F) << 6 | b(2) & 0x3F }
        else if b0 >= 0xF0 && b0 < 0xF5 && tiep(1) && tiep(2) && tiep(3) { n = 4; (b0 & 7) << 18 | (b(1) & 0x3F) << 12 | (b(2) & 0x3F) << 6 | b(3) & 0x3F }
        else { 0xFFFD };
    while read_volatile(p.add(n as usize)) == 0xCC {
        let dau = read_volatile(p.add(n as usize + 1)) as u32;
        let (c, mut i, mut thay) = (*ra, 0usize, 0u32);
        while i + 6 <= BANG.len() {
            let o = |k: usize| read_volatile(BANG.as_ptr().add(i + k)) as u32;
            if o(0) | o(1) << 8 == c && (o(2) | 0x80) == dau { thay = o(4) | o(5) << 8; break; }
            i += 6;
        }
        if thay == 0 { break; }
        *ra = thay;
        n += 2;
    }
    n
}

global_asm!(
    ".syntax unified", ".thumb", ".section .noi,\"ax\"",
    // bảng mã theo ngôn ngữ: Tiếng Việt (số 6) dùng mục 3, còn lại mục 2 (1252)
    ".global bang_ma", ".thumb_func", "bang_ma:",
    "ldr r3, =0x2001a76b", "ldrb r3, [r3]", "cmp r3, #6", "ite eq", "moveq r0, #3", "movne r0, #2", "bx lr",
    // các phép so với số sector của ổ (0x1b39); giữ nguyên mọi thanh ghi như lệnh cũ
    ".macro so ten, r, ve", ".global \\ten", ".thumb_func", "\\ten:", "push {{r7}}", "movw r7, #0x1b39", "cmp \\r, r7", "pop {{r7}}", "b.w \\ve", ".endm",
    "so so1, r4, ve1", "so so2, r0, ve2", "so so3, r10, ve3", "so so4, r6, ve4",
    ".global tru", ".thumb_func", "tru:", "movw r2, #0x1b39", "subs r3, r3, r2", "b.w ve5",
    ".global dau_o", ".thumb_func", "dau_o:", "ldr r4, =0x4c7000", "b.w ve6",
    // bảng sector đã dời: 0x2002f300 - 0x20013ab0 = 0x1b850
    ".macro lech r", "movw \\r, #0xb850", "movt \\r, #1", ".endm",
    ".global b1", ".thumb_func", "b1:", "lech r1", "ldr r1, [r3, r1]", "b.w vb1",
    ".global b2", ".thumb_func", "b2:", "push {{r0}}", "lech r0", "str r1, [r3, r0]", "pop {{r0}}", "b.w vb2",
    ".global b3", ".thumb_func", "b3:", "push {{r1}}", "lech r1", "ldr r0, [r0, r1]", "pop {{r1}}", "b.w vb3",
    ".global b4", ".thumb_func", "b4:", "push {{r1}}", "lech r1", "ldr r2, [r2, r1]", "pop {{r1}}", "b.w vb4",
    ".global b5", ".thumb_func", "b5:", "ldr r0, =0x2002f300", "b.w vb5",
    ".global b6", ".thumb_func", "b6:", "ldr r0, =0x2002f300", "b.w vb6",
    ".ltorg",
);
