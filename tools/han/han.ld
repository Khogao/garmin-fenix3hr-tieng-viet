thieu = 0x2473a | 1; co_hinh = 0x2474a | 1; tim_lai = 0x247ae | 1; la_chu_cai = 0x6e750 | 1;
SECTIONS { . = DIA_CHI; .text : { *(.noi) *(.text*) *(.rodata*) } /DISCARD/ : { *(.ARM*) *(.comment*) *(.data*) *(.bss*) *(.debug*) } }
