ve1 = 0x3a404 | 1; ve2 = 0x117afc | 1; ve3 = 0x145496 | 1; ve4 = 0x14585c | 1; ve5 = 0x117b22 | 1; ve6 = 0x14d79a | 1; vb1 = 0x145434 | 1; vb2 = 0x14543a | 1; vb3 = 0x1454c4 | 1; vb4 = 0x14560c | 1; vb5 = 0x14d7be | 1; vb6 = 0x14dc64 | 1;
SECTIONS { . = DIA_CHI; .text : { *(.noi) *(.text*) *(.rodata*) } /DISCARD/ : { *(.ARM*) *(.comment*) *(.data*) *(.bss*) *(.debug*) } }
