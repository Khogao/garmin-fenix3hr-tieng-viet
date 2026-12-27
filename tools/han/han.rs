// Đoạn mã chạy trong đồng hồ: nạp out/hanzi.bin vào vùng nhớ 0x89 lúc khởi động, và lấy hình chữ Hán khi vẽ thông báo.
// Dịch bằng dung_3_han.py. Mọi địa chỉ là của firmware 5.60, máy 006-B2413-00.
#![no_std]
#![no_main]
use core::{arch::{asm, global_asm}, mem::transmute, ptr::{read_volatile, write_volatile}};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! { loop {} }

const VUNG: u32 = 0x89; // vùng 256 KB, vốn chỉ dùng ghi ERR_RAM.bin khi đồng hồ gặp lỗi
const O: *mut *mut u8 = 0x2002_ff48 as *mut *mut u8; // ô nhớ sau .bss, được xóa về 0 lúc khởi động
const CO: usize = 17;
const MOT: u32 = 37;
const KHO: usize = 256; // nửa sau bộ đệm: chứa dữ liệu vừa đọc
const DAU_BANG: usize = 504; // 8 byte cuối bộ đệm: vị trí bảng số hình và vị trí hình
const DO_RONG: u32 = 0x248f1; // hàm đo độ rộng gọi từ đây

macro_rules! ham { ($ten:ident, $dc:expr, ($($a:ident: $t:ty),*) -> $r:ty) => {
    #[inline(always)] unsafe fn $ten($($a: $t),*) -> $r { let f: unsafe extern "C" fn($($t),*) -> $r = transmute($dc as usize | 1); f($($a),*) }
}}
ham!(doc_vung, 0x1045cc, (v: u32, o: u32, n: u32, p: *mut u8) -> u32);
ham!(ghi_vung, 0x10f98, (v: u32, o: u32, n: u32, p: *const u8) -> u32);
ham!(xoa_vung, 0x10d468, (v: u32) -> u32);
ham!(mo_tep, 0x946b0, (f: *mut u32, ten: *const u8, kieu: u32) -> u32);
ham!(dong_tep, 0x94a84, (f: *mut u32) -> u32);
ham!(doc_tep, 0x12b4cc, (f: *mut u32, p: *mut u8, n: u32, da: *mut u32) -> u32);
ham!(cap_phat, 0x11df3c, (n: u32) -> *mut u8);
ham!(tra_lai, 0x8638c, (p: *mut u8) -> ());

#[inline(always)]
unsafe fn r32(p: *const u8) -> u32 { read_volatile(p as *const u32) }

/// Chạy một lần lúc khởi động, thay cho hàm chép ERR_RAM.bin ở 0x165b34.
#[no_mangle]
unsafe extern "C" fn nap() {
    if !read_volatile(O).is_null() { return; }
    let p = cap_phat(512);
    if p.is_null() { return; }
    let mut cu = [0u32; 4];
    let mut moi = [0u32; 4];
    let mut f = [0u32; 8];
    let mut da = 0u32;
    if mo_tep(f.as_mut_ptr(), b"0:\\GARMIN\\TEXT\\hanzi.bin\0".as_ptr(), 1) == 0 {
        if doc_tep(f.as_mut_ptr(), p, 512, &mut da) == 0 && da == 512 && r32(p) == u32::from_le_bytes(*b"HAN1") {
            doc_vung(VUNG, 0, 16, cu.as_mut_ptr() as *mut u8);
            let mut khac = 0;
            for i in 0..4 { moi[i] = r32(p.add(4 * i)); khac |= moi[i] ^ cu[i]; }
            if khac != 0 {
                xoa_vung(VUNG);
                let mut o = 0u32;
                let mut dau = 16u32; // 16 byte đầu ghi sau cùng: đang chép mà tắt máy thì lần sau chép lại
                loop {
                    if o + da > 0x40000 { break; }
                    ghi_vung(VUNG, o + dau, da - dau, p.add(dau as usize));
                    o += da;
                    dau = 0;
                    if da < 512 || o == 0x40000 { ghi_vung(VUNG, 0, 16, moi.as_ptr() as *const u8); break; }
                    if doc_tep(f.as_mut_ptr(), p, 512, &mut da) != 0 { break; }
                    if da == 0 { ghi_vung(VUNG, 0, 16, moi.as_ptr() as *const u8); break; }
                }
            }
        }
        dong_tep(f.as_mut_ptr());
    }
    doc_vung(VUNG, 0, 16, cu.as_mut_ptr() as *mut u8);
    if cu[0] == u32::from_le_bytes(*b"HAN1") {
        write_volatile(p.add(DAU_BANG) as *mut u32, cu[2]);
        write_volatile(p.add(DAU_BANG + 4) as *mut u32, cu[3]);
        write_volatile(O, p)
    } else { asm!("nop"); tra_lai(p) } // nop: không để bộ dịch gộp thành lệnh gọi có điều kiện (Unicorn mô phỏng sai)
}

/// c: ký tự; font: font đang vẽ; goi: nơi gọi hàm đọc chữ. Trả 0: không có hình; 1: đã đặt hình và độ rộng; số khác: vẽ ký tự này thay.
/// Mọi chữ Hán rộng 18 điểm, nên lúc chỉ đo độ rộng thì không đọc bộ nhớ ngoài (hàm ngắt dòng đo rất nhiều lần).
#[no_mangle]
unsafe extern "C" fn hinh(c: u32, font: *const u8, hinh: *mut *const u8, rong: *mut u32, goi: u32) -> u32 {
    if c.wrapping_sub(0xFF01) < 94 { return c - 0xFEE0; }
    let k = if c.wrapping_sub(0x4E00) < 0x5200 { c - 0x4E00 } else if c.wrapping_sub(0x3001) < 0x3F { c - 0x3000 + 0x5200 } else { return 0 };
    let b = read_volatile(O);
    let cao = read_volatile(font.add(0x16) as *const u16) as usize;
    if b.is_null() || cao < CO || cao > 48 { return 0; }
    write_volatile(hinh, b);
    write_volatile(rong, 18);
    if goi == DO_RONG { return 1; }
    let q = b.add(KHO);
    // luồng nén hợp lệ mà không cần nén: n=3, mỗi ký hiệu 8 bit, ký hiệu thoát 0x01 (không bao giờ xuất hiện)
    for i in 0..KHO { write_volatile(b.add(i), 0); }
    write_volatile(b, 0x3C);
    write_volatile(b.add(1), 0x01);
    // khối 64 chữ: u16 số thứ tự đầu khối, 8 byte bản đồ có/không. Chữ không có hình: để trống
    if doc_vung(VUNG, 16 + 10 * (k >> 6), 10, q) == 0 { return 1; }
    let bit = (k & 63) as usize;
    let co = |i: usize| (read_volatile(q.add(2 + (i >> 3))) >> (i & 7) & 1) as u32;
    if co(bit) == 0 { return 1; }
    let mut vt = read_volatile(q as *const u16) as u32;
    for i in 0..bit { vt += co(i); }
    if doc_vung(VUNG, r32(b.add(DAU_BANG)) + 2 * vt, 2, q) == 0 { return 1; }
    let so = read_volatile(q as *const u16) as u32;
    if doc_vung(VUNG, r32(b.add(DAU_BANG + 4)) + MOT * so, MOT, q) == 0 { return 1; }
    let len = read_volatile(font.add(0x18) as *const u16) as usize; // đường chân chữ
    let mut tren = if len > 14 { len - 14 } else { 0 };
    if tren > cao - CO { tren = cao - CO; }
    for i in 0..CO * CO {
        if read_volatile(q.add(i >> 3)) >> (i & 7) & 1 != 0 {
            let (y, x) = (i / CO, i % CO);
            let d = b.add(2 + (tren + y) * 5 + (x >> 2));
            write_volatile(d, read_volatile(d) | 3 << (2 * (x & 3)));
        }
    }
    1
}

// Nối vào hàm đọc chữ 0x246ac, chỗ font không có ký tự (0x247f4). Lúc này r4=font, r6=ký tự, r7=&hình, r8=&rộng.
global_asm!(
    ".syntax unified", ".thumb", ".section .noi,\"ax\"", ".global noi", ".thumb_func", "noi:",
    "mov r0, r6", "mov r1, r4", "mov r2, r7", "mov r3, r8",
    "ldr r12, [sp, #0x1c]", "push {{r5, r12}}", "str r12, [sp]", "bl hinh", "add sp, #8", // sp+0x1c: nơi gọi, hàm 0x246ac đã cất
    "cmp r0, #1", "bhi 2f", "beq 1f",
    "movs r1, #0", "b.w thieu",
    "1: b.w co_hinh",
    "2: mov r6, r0", "b.w tim_lai",
    // "có phải chữ cái không" cho hàm ngắt dòng 0x11b05c: chữ Hán không phải, để không chèn dấu gạch nối giữa hai chữ
    ".global chu_cai", ".thumb_func", "chu_cai:", "cmp.w r0, #0x3000", "bhs 3f", "b.w la_chu_cai", "3: movs r0, #0", "bx lr",
);
