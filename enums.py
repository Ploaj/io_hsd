tex_gen = [
    ("GX_TG_POS",       "Position", ""),
    ("GX_TG_NRM",       "Normal",   ""),
    ("GX_TG_BINRM",     "BiNormal", ""),
    ("GX_TG_TANGENT",   "Tangent",  ""),
    ("GX_TG_TEX0",      "Tex0",     ""),
    ("GX_TG_TEX1",      "Tex1",     ""),
    ("GX_TG_TEX2",      "Tex2",     ""),
    ("GX_TG_TEX3",      "Tex3",     ""),
    ("GX_TG_TEX4",      "Tex4",     ""),
    ("GX_TG_TEX5",      "Tex5",     ""),
    ("GX_TG_TEX6",      "Tex6",     ""),
    ("GX_TG_TEX7",      "Tex7",     ""),
    ("GX_TG_TEXCOORD0", "TexCoord0", ""),
    ("GX_TG_TEXCOORD1", "TexCoord1", ""),
    ("GX_TG_TEXCOORD2", "TexCoord2", ""),
    ("GX_TG_TEXCOORD3", "TexCoord3", ""),
    ("GX_TG_TEXCOORD4", "TexCoord4", ""),
    ("GX_TG_TEXCOORD5", "TexCoord5", ""),
    ("GX_TG_TEXCOORD6", "TexCoord6", ""),
    ("GX_TG_COLOR0",    "Color0",   ""),
    ("GX_TG_COLOR1",    "Color1",   ""),
]

texmap_ids = [
    ("GX_TEXMAP0", "TEXMAP0", ""),
    ("GX_TEXMAP1", "TEXMAP1", ""),
    ("GX_TEXMAP2", "TEXMAP2", ""),
    ("GX_TEXMAP3", "TEXMAP3", ""),
    ("GX_TEXMAP4", "TEXMAP4", ""),
    ("GX_TEXMAP5", "TEXMAP5", ""),
    ("GX_TEXMAP6", "TEXMAP6", ""),
    ("GX_TEXMAP7", "TEXMAP7", ""),
]

tex_uv_coord_input = [
    ("UV",          "UV",           ""),
    ("REFLECTION",  "Reflection",   ""),
    ("HIGHLIGHT",   "Highlight",    ""),
    ("SHADOW",      "Shadow",       ""),
    ("TOON",        "Toon",         ""),
    ("GRADATION",   "Gradation",    ""),
]

tex_wrap_mode = [
    ("CLAMP",   "Clamp",  ""),
    ("REPEAT",  "Repeat", ""),
    ("MIRROR",  "Mirror", ""),
]

tex_filter = [
    ("GX_NEAR",             "Near",  ""),
    ("GX_LINEAR",           "Linear", ""),
    ("GX_NEAR_MIP_NEAR",    "Near Mip Linear", ""),
    ("GX_LIN_MIP_NEAR",     "Linear Mip Near",  ""),
    ("GX_NEAR_MIP_LIN",     "Near Mip Linear", ""),
    ("GX_LIN_MIP_LIN",      "Linear Mip Linear", ""),
]

tev_color_cc = [
    ("GX_CC_TEXC",  "Texture Color", ""),
    ("GX_CC_TEXA",  "Texture Alpha", ""),
    ("GX_CC_ONE",   "1.0", ""),
    ("GX_CC_HALF",  "0.5", ""),
    ("GX_CC_ZERO",  "0.0", ""),
    ("KONST_RGB",   "Konst RGB", ""),
    ("KONST_RRR",   "Konst RRR", ""),
    ("KONST_GGG",   "Konst GGG", ""),
    ("KONST_BBB",   "Konst BBB", ""),
    ("KONST_AAA",   "Konst AAA", ""),
    ("TEX0_RGB",    "TEX0 RGB", ""),
    ("TEX0_AAA",    "TEX0 AAA", ""),
    ("TEX1_RGB",    "TEX1 RGB", ""),
    ("TEX1_AAA",    "TEX1 AAA", ""),
]

tev_alpha_ca = [
    ("GX_CC_TEXA",  "Texture Alpha", ""),
    ("GX_CC_ZERO",  "0.0", ""),
    ("KONST_R",     "Konst R", ""),
    ("KONST_G",     "Konst G", ""),
    ("KONST_B",     "Konst B", ""),
    ("KONST_A",     "Konst A", ""),
    ("TEX0_A",      "TEX0 A", ""),
    ("TEX1_A",      "TEX1 A", ""),
]

color_pass_operation = [
    ("NONE",        "None",         ""),
    ("ALPHA_MASK",  "Alpha Mask",   ""),
    ("RGB_MASK",    "RGB Mask",     ""),
    ("BLEND",       "Blend",        ""),
    ("MODULATE",    "Multiply",     ""),
    ("REPLACE",     "Replace",      ""),
    ("PASS",        "Pass",         ""),
    ("ADD",         "Add",          ""),
    ("SUB",         "Subtract",     ""),
]

alpha_pass_operation = [
    ("NONE",        "None",         ""),
    ("ALPHA_MASK",  "Alpha Mask",   ""),
    ("BLEND",       "Blend",        ""),
    ("MODULATE",    "Multiply",     ""),
    ("REPLACE",     "Replace",      ""),
    ("PASS",        "Pass",         ""),
    ("ADD",         "Add",          ""),
    ("SUB",         "Subtract",     ""),
]

tev_bias = [
    ("GX_TB_ZERO",      "0.0",  ""),
    ("GX_TB_ADDHALF",   "+0.5", ""),
    ("GX_TB_SUBHALF",   "-0.5", ""),
]

tev_scale = [
    ("GX_CS_SCALE_1",   "1.0",  ""),
    ("GX_CS_SCALE_2",   "2.0", ""),
    ("GX_CS_SCALE_4",   "4.0", ""),
    ("GX_CS_DIVIDE_2",  "0.5", ""),
]

tev_color_op = [
    ("GX_TEV_ADD",              "Add",  ""),
    ("GX_TEV_SUB",              "Subtract", ""),

    ("GX_TEV_COMP_R8_GT",       "R8_GT", ""),
    ("GX_TEV_COMP_R8_EQ",       "R8_EQ", ""),
    ("GX_TEV_COMP_GR16_GT",     "GR16_GT", ""),
    ("GX_TEV_COMP_GR16_EQ",     "GR16_EQ", ""),
    ("GX_TEV_COMP_BGR24_GT",    "BGR24_GT", ""),
    ("GX_TEV_COMP_BGR24_EQ",    "BGR24_EQ", ""),
    ("GX_TEV_COMP_RGB8_GT",     "RGB8_GT", ""),
    ("GX_TEV_COMP_RGB8_EQ",     "RGB8_EQ", ""),
]

tev_alpha_op = [
    ("GX_TEV_ADD",              "Add",  ""),
    ("GX_TEV_SUB",              "Subtract", ""),

    ("GX_TEV_COMP_R8_GT",       "R8_GT", ""),
    ("GX_TEV_COMP_R8_EQ",       "R8_EQ", ""),
    ("GX_TEV_COMP_GR16_GT",     "GR16_GT", ""),
    ("GX_TEV_COMP_GR16_EQ",     "GR16_EQ", ""),
    ("GX_TEV_COMP_BGR24_GT",    "BGR24_GT", ""),
    ("GX_TEV_COMP_BGR24_EQ",    "BGR24_EQ", ""),
    ("GX_TEV_COMP_A8_GT",       "A8_GT", ""),
    ("GX_TEV_COMP_A8_EQ",       "A8_EQ", ""),
]

gx_blend_mode = [
    ("GX_NONE",         "None", ""),
    ("GX_BLEND",        "Blend", ""),
    ("GX_LOGIC",        "Logic", ""),
    ("GX_SUBTRACT",     "Subtract", ""),
]

gx_blend_factor = [
    ("GX_BL_ZERO",          "Zero", ""),
    ("GX_BL_ONE",           "One", ""),
    ("GX_BL_SRCCLR",        "SrcColor", ""),
    ("GX_BL_INVSRCCLR",     "Inverse SrcColor", ""),
    ("GX_BL_SRCALPHA",      "SrcAlpha", ""),
    ("GX_BL_INVSRCALPHA",   "Inverse SrcAlpha", ""),
    ("GX_BL_DSTALPHA",      "DstAlpha", ""),
    ("GX_BL_INVDSTALPHA",   "Inverse DstAlpha", ""),
]

gx_logic_op = [
    ("GX_LO_CLEAR",     "Clear",            ""),
    ("GX_LO_AND",       "And",              ""),
    ("GX_LO_REVAND",    "Reverse And",      ""),
    ("GX_LO_COPY",      "Copy",             ""),
    ("GX_LO_INVAND",    "Inverse And",      ""),
    ("GX_LO_NOOP",      "No Op",            ""),
    ("GX_LO_XOR",       "Xor",              ""),
    ("GX_LO_OR",        "Or",               ""),
    ("GX_LO_NOR",       "Nor",              ""),
    ("GX_LO_EQUIV",     "Equal Inverse",    ""),
    ("GX_LO_INV",       "Inverse",          ""),
    ("GX_LO_REVOR",     "Reverse Or",       ""),
    ("GX_LO_INVCOPY",   "Inverse Copy",     ""),
    ("GX_LO_INVOR",     "Inverse Or",       ""),
    ("GX_LO_NAND",      "Not And",          ""),
    ("GX_LO_SET",       "Set",              ""),
]

gx_compare = [
    ("Never",   "Never", ""),
    ("Less",    "Less", ""),
    ("Equal",   "Equal", ""),
    ("LEqual",  "LEqual", ""),
    ("Greater", "Greater", ""),
    ("NEqual",  "NEqual", ""),
    ("GEqual",  "GEqual", ""),
    ("Always",  "Always", ""),
]

gx_alpha_op = [
    ("And",     "And", ""),
    ("Or",      "Or", ""),
    ("XOR",     "Xor", ""),
    ("XNOR",    "Xnor", ""),
]

gx_img_fmt = [
    ("I4",      "I4",       "Intensity, 4bpp"),
    ("I8",      "I8",       "Intensity, 8bpp"),
    ("IA4",     "IA4",      "Intensity, Alpha, 8bpp"),
    ("IA8",     "IA8",      "Intensity, Alpha, 16bpp"),
    ("RGB565",  "RGB565",   "RGB, 16bpp"),
    ("RGB5A3",  "RGB5A3",   "RGB, Alpha, 16bpp"),
    ("RGBA8",   "RGBA8",    "RGB, Alpha, 32bpp"),
    ("CI4",     "CI4",      "Indexed, 4bpp"),
    ("CI8",     "CI8",      "Indexed, 8bpp"),
    ("CI14X2",  "CI14X2",   "Indexed, 14bpp"),
    ("CMP",     "CMP",      "S3TC Compressed"),
]

gx_tlut_fmt = [
    ("IA8",     "IA8",      "Intensity, 8bpp"),
    ("RGB565",  "RGB565",   "RGB, 16bpp"),
    ("RGB5A3",  "RGB5A3",   "RGB, Alpha, 16bpp"),
]