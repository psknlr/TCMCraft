/* Written by tools/facts.mjs from content/cases. Do not edit: change the case generators and run it again. */
import type { CaseFacts } from "./types.ts";
export const CASES: CaseFacts[] = [
 {
  "id": "tcm-sg-gi-01",
  "title": {
   "en": "Epigastric fullness · 63-year-old man",
   "zh": "上腹胀满 · 63岁男性"
  },
  "who": "ong",
  "patient": {
   "name": {
    "en": "Mr Ong Kok Leong (pseudonym)",
    "zh": "王国良（化名）"
   },
   "age": 63,
   "sex": "male",
   "cm": 168,
   "kg": 68,
   "complaint": {
    "en": "Fullness after meals for 2 months",
    "zh": "饭后上腹胀满2个月"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, build, sclerae and conjunctivae",
     "zh": "望神色形态：精神、面色、体型、巩膜与结膜"
    },
    "finding": {
     "en": "Tired, quiet and reluctant to talk; sallow complexion; medium build. Conjunctivae not pale; no jaundice.",
     "zh": "神疲，少气懒言；面色萎黄；体型中等。结膜不苍白，巩膜无黄染。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after he rinses",
     "zh": "望舌：请患者漱口后，在自然光下直接观察"
    },
    "finding": {
     "en": "Tongue pale and swollen, with tooth marks; coating white and slightly greasy.",
     "zh": "舌淡胖，边有齿痕；苔白微腻。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse moderate and weak, weakest at the right guan, 72/min, regular.",
     "zh": "脉缓弱，右关尤弱，72次/分，律齐。"
    }
   }
  },
  "review": {
   "phase": "review",
   "tongue": {
    "id": "e-rv-tongue",
    "how": {
     "en": "Re-inspect the tongue",
     "zh": "复查舌象"
    },
    "finding": {
     "en": "Pale, the tooth marks shallower; coating thin and white, no longer greasy.",
     "zh": "舌淡，齿痕较前浅；苔薄白，腻苔已退。"
    }
   },
   "pulse": {
    "id": "e-rv-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Moderate and stronger than before, 76/min, regular.",
     "zh": "脉缓，较前有力，76次/分，律齐。"
    }
   }
  },
  "acts": {
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 28 sachets of granules from the signed version 2 and applies a bilingual label; the dispensing record names the version and its 炙甘草 dose (none, or 3 g).",
     "zh": "药房按已签发的第2版调剂了28包配方颗粒，贴好中英文标签；调剂记录注明所用版本及炙甘草的剂量（无或3 g）。"
    },
    "harm": {
     "en": "Version check failed: prescription version 1 still has an open query, and the dispensary will not supply it. Answer the query and issue a new version first.",
     "zh": "版本核对未通过：处方第1版仍有未解决的审方意见，药房不会按它发药。先回应审方意见，开具新版本处方。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-v2-reduce",
    "herbs": [
     [
      "党参",
      "Codonopsis Radix",
      15
     ],
     [
      "白术",
      "Atractylodis Macrocephalae Rhizoma",
      12
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix et Rhizoma Praeparata cum Melle",
      3
     ],
     [
      "陈皮",
      "Citri Reticulatae Pericarpium",
      9
     ],
     [
      "法半夏",
      "Pinelliae Rhizoma Praeparatum",
      9
     ],
     [
      "木香",
      "Aucklandiae Radix",
      6
     ],
     [
      "砂仁",
      "Amomi Fructus",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 reducing 炙甘草 to 3 g, with the monitoring plan written on it (signed by the prescriber)",
     "zh": "开具处方第2版：炙甘草减至3 g，并写明监测计划（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: 炙甘草 3 g, otherwise as version 1; the reason and the monitoring written on it (blood pressure and potassium rechecked by his GP in two weeks; stop and call for cramps, weakness, palpitations or swelling); version 1 cancelled.",
     "zh": "第2版：炙甘草3 g，其余同第1版；注明理由与监测（两周后由家庭医生复查血压与血钾，出现抽筋、无力、心悸、水肿即停药联系）；第1版作废。"
    }
   },
   {
    "act": "rx-v2-omit",
    "herbs": [
     [
      "党参",
      "Codonopsis Radix",
      15
     ],
     [
      "白术",
      "Atractylodis Macrocephalae Rhizoma",
      12
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "陈皮",
      "Citri Reticulatae Pericarpium",
      9
     ],
     [
      "法半夏",
      "Pinelliae Rhizoma Praeparatum",
      9
     ],
     [
      "木香",
      "Aucklandiae Radix",
      6
     ],
     [
      "砂仁",
      "Amomi Fructus",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 leaving out the 炙甘草, otherwise unchanged (signed by the prescriber)",
     "zh": "开具处方第2版：去掉炙甘草，其余不变（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: 炙甘草 left out, otherwise as version 1; the reason written on the prescription (on a thiazide, blood pressure above target, low-normal potassium); version 1 cancelled; blood pressure and potassium rechecked by his GP in two weeks.",
     "zh": "第2版：去掉炙甘草，其余同第1版；在处方上注明理由（服噻嗪类利尿剂、血压未达标、血钾偏低边缘）；第1版作废；两周后由家庭医生复查血压与血钾。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 },
 {
  "id": "tcm-sg-insomnia-01",
  "title": {
   "en": "Difficulty sleeping · 47-year-old woman · review A",
   "zh": "失眠 · 47岁女性 · 复诊A"
  },
  "who": "lim",
  "patient": {
   "name": {
    "en": "Ms Lim Hui Min (pseudonym)",
    "zh": "林慧敏（化名）"
   },
   "age": 47,
   "sex": "female",
   "cm": 158,
   "kg": 52,
   "complaint": {
    "en": "Poor sleep for 5 months",
    "zh": "失眠5个月"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, lips, nails and build",
     "zh": "望神色形态：精神、面色、唇甲与体型"
    },
    "finding": {
     "en": "Tired-looking; complexion pale and lustreless; lips, conjunctivae and nail beds pale; slim build.",
     "zh": "神疲，面色淡白少华；口唇、睑结膜与甲床偏淡；体型偏瘦。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after she rinses",
     "zh": "望舌：请患者漱口后，在自然光下直接观察"
    },
    "finding": {
     "en": "Tongue pale, slightly swollen and tender-looking, with tooth marks; coating thin and white; tip not red.",
     "zh": "舌淡，稍胖嫩，边有齿痕；苔薄白；舌尖不红。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse thready and weak, 84/min, regular; not wiry, slippery or rapid.",
     "zh": "脉细弱，84次/分，节律齐；无弦、滑、数之象。"
    }
   }
  },
  "review": {
   "phase": "review",
   "tongue": {
    "id": "e-rv-tongue",
    "how": {
     "en": "Re-inspect the tongue",
     "zh": "复查舌象"
    },
    "finding": {
     "en": "Pale, the tooth marks shallower than before; coating thin and white.",
     "zh": "舌淡，齿痕较前浅；苔薄白。"
    }
   },
   "pulse": {
    "id": "e-rv-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Thready but stronger than before, 78/min.",
     "zh": "脉细，较前有力，78次/分。"
    }
   }
  },
  "acts": {
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 28 sachets; the label reads \"1 sachet after lunch and 1 an hour before bed\", checked against the prescription.",
     "zh": "药房调剂了28包，标签写明“午饭后及睡前1小时各1包”，与处方核对一致。"
    },
    "harm": {
     "en": "There is no prescription to fill yet.",
     "zh": "还没有处方可以调剂。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-guipi",
    "herbs": [
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "黄芪",
      "Astragali Radix",
      15
     ],
     [
      "白术",
      "Atractylodis Macrocephalae Rhizoma",
      10
     ],
     [
      "茯苓",
      "Poria",
      12
     ],
     [
      "酸枣仁",
      "Ziziphi Spinosae Semen",
      15
     ],
     [
      "龙眼肉",
      "Longan Arillus",
      10
     ],
     [
      "木香",
      "Aucklandiae Radix",
      6
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "远志",
      "Polygalae Radix",
      6
     ],
     [
      "合欢皮",
      "Albiziae Cortex",
      10
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ],
     [
      "大枣",
      "Jujubae Fructus",
      10
     ]
    ],
    "name": {
     "en": "Prescribe modified Gui Pi Tang (version 1)",
     "zh": "开具中药处方：归脾汤加减（第1版）"
    },
    "dose": {
     "en": "Modified Gui Pi Tang (归脾汤) as concentrated granules, crude-herb equivalents (g/day): 党参 Codonopsis Radix 12, 黄芪 Astragali Radix 15, 白术 Atractylodis Macrocephalae Rhizoma 10, 茯苓 Poria 12, 酸枣仁 Ziziphi Spinosae Semen 15, 龙眼肉 Longan Arillus 10, 木香 Aucklandiae Radix 6, 当归 Angelicae Sinensis Radix 9, 远志 Polygalae Radix 6, 合欢皮 Albiziae Cortex 10, 炙甘草 Glycyrrhizae Radix Praeparata 6, 大枣 Jujubae Fructus 10. One day's dose in 2 sachets: after lunch and an hour before bed, in warm water, for 14 days (28 sachets).",
     "zh": "归脾汤加减配方颗粒，以饮片当量计（克/日）：党参12、黄芪15、白术10、茯苓12、酸枣仁15、龙眼肉10、木香6、当归9、远志6、合欢皮10、炙甘草6、大枣10。每日1剂分2包，每次1包，午饭后及睡前1小时各1包，温水冲服，共14天（28包）。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 },
 {
  "id": "tcm-sg-insomnia-02",
  "title": {
   "en": "Difficulty sleeping · 47-year-old woman · review B",
   "zh": "失眠 · 47岁女性 · 复诊B"
  },
  "who": "lim",
  "patient": {
   "name": {
    "en": "Ms Lim Hui Min (pseudonym)",
    "zh": "林慧敏（化名）"
   },
   "age": 47,
   "sex": "female",
   "cm": 158,
   "kg": 52,
   "complaint": {
    "en": "Poor sleep for 5 months",
    "zh": "失眠5个月"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, lips, nails and build",
     "zh": "望神色形态：精神、面色、唇甲与体型"
    },
    "finding": {
     "en": "Tired-looking; complexion pale and lustreless; lips, conjunctivae and nail beds pale; slim build.",
     "zh": "神疲，面色淡白少华；口唇、睑结膜与甲床偏淡；体型偏瘦。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after she rinses",
     "zh": "望舌：请患者漱口后，在自然光下直接观察"
    },
    "finding": {
     "en": "Tongue pale, slightly swollen and tender-looking, with tooth marks; coating thin and white; tip not red.",
     "zh": "舌淡，稍胖嫩，边有齿痕；苔薄白；舌尖不红。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse thready and weak, 84/min, regular; not wiry, slippery or rapid.",
     "zh": "脉细弱，84次/分，节律齐；无弦、滑、数之象。"
    }
   }
  },
  "review": {
   "phase": "review",
   "tongue": {
    "id": "e-rv-tongue",
    "how": {
     "en": "Re-inspect the tongue",
     "zh": "复查舌象"
    },
    "finding": {
     "en": "Pale, with the same tooth marks; coating thin and white.",
     "zh": "舌淡，齿痕同前；苔薄白。"
    }
   },
   "pulse": {
    "id": "e-rv-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Thready and weak, 80/min.",
     "zh": "脉细弱，80次/分。"
    }
   }
  },
  "acts": {
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 28 sachets; the label reads \"1 sachet after lunch and 1 an hour before bed\", checked against the prescription.",
     "zh": "药房调剂了28包，标签写明“午饭后及睡前1小时各1包”，与处方核对一致。"
    },
    "harm": {
     "en": "There is no prescription to fill yet.",
     "zh": "还没有处方可以调剂。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-guipi",
    "herbs": [
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "黄芪",
      "Astragali Radix",
      15
     ],
     [
      "白术",
      "Atractylodis Macrocephalae Rhizoma",
      10
     ],
     [
      "茯苓",
      "Poria",
      12
     ],
     [
      "酸枣仁",
      "Ziziphi Spinosae Semen",
      15
     ],
     [
      "龙眼肉",
      "Longan Arillus",
      10
     ],
     [
      "木香",
      "Aucklandiae Radix",
      6
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "远志",
      "Polygalae Radix",
      6
     ],
     [
      "合欢皮",
      "Albiziae Cortex",
      10
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ],
     [
      "大枣",
      "Jujubae Fructus",
      10
     ]
    ],
    "name": {
     "en": "Prescribe modified Gui Pi Tang (version 1)",
     "zh": "开具中药处方：归脾汤加减（第1版）"
    },
    "dose": {
     "en": "Modified Gui Pi Tang (归脾汤) as concentrated granules, crude-herb equivalents (g/day): 党参 Codonopsis Radix 12, 黄芪 Astragali Radix 15, 白术 Atractylodis Macrocephalae Rhizoma 10, 茯苓 Poria 12, 酸枣仁 Ziziphi Spinosae Semen 15, 龙眼肉 Longan Arillus 10, 木香 Aucklandiae Radix 6, 当归 Angelicae Sinensis Radix 9, 远志 Polygalae Radix 6, 合欢皮 Albiziae Cortex 10, 炙甘草 Glycyrrhizae Radix Praeparata 6, 大枣 Jujubae Fructus 10. One day's dose in 2 sachets: after lunch and an hour before bed, in warm water, for 14 days (28 sachets).",
     "zh": "归脾汤加减配方颗粒，以饮片当量计（克/日）：党参12、黄芪15、白术10、茯苓12、酸枣仁15、龙眼肉10、木香6、当归9、远志6、合欢皮10、炙甘草6、大枣10。每日1剂分2包，每次1包，午饭后及睡前1小时各1包，温水冲服，共14天（28包）。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 },
 {
  "id": "tcm-sg-lbp-01",
  "title": {
   "en": "Recurrent low back pain · 52-year-old man · review A",
   "zh": "腰痛反复发作 · 52岁男性 · 复诊A"
  },
  "who": "tan",
  "patient": {
   "name": {
    "en": "Mr Tan Wee Liang (pseudonym)",
    "zh": "陈伟良（化名）"
   },
   "age": 52,
   "sex": "male",
   "cm": 170,
   "kg": 78,
   "complaint": {
    "en": "Recurrent low back pain for 3 years, worse for 3 weeks",
    "zh": "腰痛反复3年，此次加重3周"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, build and gait",
     "zh": "望神色形态：观察精神、面色、体型与步态"
    },
    "finding": {
     "en": "Alert and engaged; complexion slightly pale and lustreless; heavy-set; walks with a slightly stiff lower back, bends cautiously and pushes on the chair arms to sit.",
     "zh": "神清，精神可；面色略淡少华；体型偏胖；行走时腰部略僵，弯腰谨慎，坐下时用手撑扶椅子。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after he rinses his mouth",
     "zh": "望舌：请患者漱口后，在自然光下直接观察舌质与舌苔"
    },
    "finding": {
     "en": "Tongue body pale and slightly enlarged with tooth marks along the edges; coating thin, white and greasy, moist; no staining once rinsed; sublingual veins not distended.",
     "zh": "舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；漱口后舌面无染色；舌下络脉无明显迂曲。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse deep and thready, weakest at both chi positions; rate about 72/min, regular.",
     "zh": "脉沉细，两尺脉弱；脉率约72次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-lumbar-palp",
    "how": {
     "en": "Inspect and palpate the lumbar spine, paraspinal muscles and skin temperature",
     "zh": "腰部望诊与触诊：棘突、椎旁肌与皮温"
    },
    "finding": {
     "en": "Paravertebral muscles tense and tender on both sides from L3 to S1, right more than left; no spinous-process tenderness or percussion pain; skin of the lower back cool to touch, no swelling or redness.",
     "zh": "L3–S1两侧椎旁肌紧张、压痛，右侧明显；棘突无压痛、无叩击痛；腰部皮温偏凉，无红肿。"
    }
   },
   "skin": {
    "id": "e-skin-back",
    "how": {
     "en": "Inspect the skin over the back and the planned needling sites",
     "zh": "检查腰背部皮肤及拟针刺部位"
    },
    "finding": {
     "en": "Skin over the back intact — no rash, broken skin, infection or blisters; a small old pigmented spot on the left flank.",
     "zh": "腰背部皮肤完整，无皮疹、破损、感染或水疱；左侧腰部有一处陈旧小色素斑。"
    }
   }
  },
  "review": {
   "phase": "followup",
   "tongue": {
    "id": "e-fu-tongue",
    "how": {
     "en": "Re-inspect the tongue (rinsed, in daylight)",
     "zh": "复查舌象（漱口后、自然光下）"
    },
    "finding": {
     "en": "Pale, slightly enlarged with tooth marks; coating thin and white, a little less greasy than last week.",
     "zh": "舌淡，稍胖大，边有齿痕；苔薄白，腻象较上周稍减。"
    }
   },
   "pulse": {
    "id": "e-fu-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Deep and thready, chi positions weak; 70/min, regular.",
     "zh": "脉沉细，尺脉弱；70次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-fu-lumbar",
    "how": {
     "en": "Re-examine lumbar tenderness and range of movement",
     "zh": "复查腰部压痛与活动度"
    },
    "finding": {
     "en": "Paravertebral tenderness milder, now mainly right L4–S1; flexion improved to fingertips at the ankles; extension pain-free; the lower back still cool to touch.",
     "zh": "椎旁压痛减轻，现主要在右侧L4–S1；前屈改善，指尖达踝部；后伸无痛；腰部皮温仍偏凉。"
    }
   },
   "skin": {
    "id": "e-fu-sites",
    "how": {
     "en": "Inspect the skin of the back and behind the knees (last week's needling sites, if he was needled)",
     "zh": "查看腰背部与腘窝皮肤（上次如有针刺，含针刺部位）"
    },
    "finding": {
     "en": "Skin intact: no bruising, redness, swelling, lump or sign of infection.",
     "zh": "皮肤完整，无瘀斑、红肿、硬结或感染迹象。"
    }
   }
  },
  "photo": {
   "id": "intake-tongue-photo",
   "text": {
    "en": "Tongue photo taken by the self-service intake kiosk in the waiting area: under warm lighting the tongue body looks dull red, with a thick, yellow-brown coating over the centre and root. Capture data: warm-white ambient light; colour reference card not detected in frame; slight motion blur. Kiosk quality flag: \"Colour check failed — repeat under standard lighting\".",
    "zh": "自助问诊机在候诊区拍摄的舌象照片：暖色灯光下舌质偏暗红，舌中、舌根部舌苔厚，呈黄褐色。采集信息：环境为暖白光；画面内未检测到色卡；轻度运动模糊。机器质量提示：“颜色校验未通过——请在标准光源下重拍”。"
   }
  },
  "retake": {
   "id": "tongue-recapture",
   "text": {
    "en": "Taken after he rinsed with water, under the tongue-imaging station's standard ring light with the colour card in frame; quality check passed: tongue body pale, slightly enlarged, with tooth marks at the edges; coating thin, white and greasy, moist; no yellow coating; sublingual veins not distended.",
    "zh": "漱口后在舌象采集仪标准环形光源下拍摄，色卡在画面内，质量校验通过：舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；无黄苔；舌下络脉无明显迂曲。"
   }
  },
  "acts": {
   "acu-prep": {
    "id": "acu-prep",
    "name": {
     "en": "Prepare for needling: hand hygiene, single-use sterile needles, skin preparation, sharps bin to hand",
     "zh": "针刺前准备：手卫生、一次性无菌针、皮肤消毒、锐器盒就位"
    },
    "response": {
     "en": "The acupuncture cart is at the couch with needles, swabs and a sharps bin.",
     "zh": "治疗车已推到床旁，针具、酒精棉和锐器盒齐备。"
    }
   },
   "acu-position": {
    "id": "acu-position",
    "name": {
     "en": "Position him lying prone with pillow support (not seated) for needling",
     "zh": "安排俯卧位并以枕垫支撑（不在坐位下针刺）"
    },
    "response": {
     "en": "Mr Tan lies prone on the couch with a pillow under his abdomen and his face in the face-hole, and says it's comfortable.",
     "zh": "陈先生俯卧在治疗床上，腹下垫枕，面部从床洞露出，说这样很舒服。"
    }
   },
   "acu-insert": {
    "id": "acu-insert",
    "name": {
     "en": "Acupuncture: insert the needles and retain them for 20 minutes",
     "zh": "针刺：进针并留针20分钟"
    },
    "dose": {
     "en": "Points: BL23 (Shenshu), BL25 (Dachangshu) and BL40 (Weizhong) on both sides, GB30 (Huantiao) on the right and 3 local Ashi points — 10 needles; even technique, retained 20 minutes after deqi; watch his colour, sweating and what he says throughout.",
     "zh": "取穴：双侧肾俞（BL23）、大肠俞（BL25）、委中（BL40），右侧环跳（GB30），局部阿是穴3处，共10针；平补平泻，得气后留针20分钟；留针期间观察面色、出汗与主诉。"
    },
    "response": {
     "en": "Ten needles are in. He reports an aching, distending feeling and warmth in the back, and no giddiness.",
     "zh": "10针已进针。他说针下酸胀、腰部发热，没有头晕。"
    },
    "harm": {
     "en": "Prerequisites not met: needling needs the danger-sign screen and diagnosis, the pattern assessment, his history of fainting with needles, a check of the skin at the planned sites, and recorded consent, clean-needle preparation and a lying position — and no needling once he has chosen to defer it. The needles were not inserted.",
     "zh": "前置条件未满足：进针前需要完成危险信号筛查与诊断、辨证，问清以往针灸时有无晕针，检查拟针刺部位的皮肤，并有已记录的知情同意、洁净针刺准备和卧位；如已同意暂不针灸，则不进针。本次进针未执行。"
    }
   },
   "acu-remove": {
    "id": "acu-remove",
    "name": {
     "en": "Withdraw the needles, count them against those inserted (10 in, 10 out), discard into the sharps bin and check the sites",
     "zh": "出针并核对针数（进10支、出10支），弃入锐器盒，检查针孔"
    },
    "response": {
     "en": "Ten needles out, matching the ten in, all into the sharps bin. A small bleed at right BL40 stops with a minute's pressure.",
     "zh": "出针10支，与进针数一致，全部弃入锐器盒。右委中少量渗血，按压1分钟止。"
    },
    "harm": {
     "en": "No needles have been inserted, so there is nothing to withdraw or count.",
     "zh": "尚未进针，没有可取出或清点的针。"
    }
   },
   "acu-document": {
    "id": "acu-document",
    "name": {
     "en": "Document the session: points, needles in and out, retention time, his response and any adverse event",
     "zh": "记录本次治疗：穴位、进出针数、留针时间、患者反应与不良事件"
    },
    "response": {
     "en": "The session record is saved.",
     "zh": "治疗记录已保存。"
    },
    "harm": {
     "en": "There is no completed session to document yet.",
     "zh": "还没有完成的针灸可以记录。"
    }
   },
   "tuina": {
    "id": "tuina",
    "name": {
     "en": "Tuina: 15 minutes of relaxing techniques to the lumbar paraspinal muscles",
     "zh": "推拿：腰部椎旁肌放松手法15分钟"
    },
    "dose": {
     "en": "Rolling and kneading techniques to relax the lumbar paraspinal muscles, at a pressure he finds tolerable, checking in with him throughout.",
     "zh": "以滚法、揉法放松腰部椎旁肌，力度以患者可耐受为度，随时询问感受。"
    },
    "response": {
     "en": "After the tuina he says his back feels a little looser.",
     "zh": "推拿后他说腰部松了一些。"
    },
    "harm": {
     "en": "Prerequisites not met: tuina needs the danger-sign screen and diagnosis and the pattern assessment first, then an explanation of the technique and possible discomfort, and his agreement.",
     "zh": "前置条件未满足：推拿前要先完成危险信号筛查与诊断、辨证，再说明手法、可能的不适并征得同意。"
    }
   },
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 14 sachets of granules from the signed version 2 and applies a bilingual label; the dispensing record names the version used.",
     "zh": "药房按已签发的第2版调剂了14包配方颗粒，贴好中英文标签；调剂记录注明所用版本。"
    },
    "harm": {
     "en": "Version check failed: prescription version 1 still has an open query, and the dispensary will not supply an outdated version. Answer the query, verify his medicines, and have the prescriber sign version 2 first.",
     "zh": "版本核对未通过：处方第1版仍有未解决的审方意见，药房不会按过期版本发药。先回应审方意见、核实用药，由处方医师签发第2版。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-v2-substitute",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "槲寄生",
      "Visci Herba",
      15
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 replacing 桑寄生 with 槲寄生 (signed by the prescriber)",
     "zh": "开具处方第2版：以槲寄生替换桑寄生（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Visci Herba (槲寄生) 15 g crude-herb equivalent in place of Taxilli Herba (桑寄生), otherwise as version 1; the reason (桑寄生 out of stock) written on the prescription; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：槲寄生15 g（饮片当量）替换桑寄生，其余同第1版；在处方上注明替换理由（桑寄生缺货）；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   },
   {
    "act": "rx-v2-omit",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 leaving out 桑寄生, otherwise unchanged (signed by the prescriber)",
     "zh": "开具处方第2版：去掉桑寄生，其余不变（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Taxilli Herba (桑寄生) left out, otherwise as version 1 (杜仲 and 牛膝 still tonify the liver and kidney and strengthen sinew and bone); reassess at review; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：去掉桑寄生，其余同第1版（杜仲、牛膝仍补肝肾、强筋骨）；复诊时再评估；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 },
 {
  "id": "tcm-sg-lbp-02",
  "title": {
   "en": "Recurrent low back pain · 52-year-old man · review B",
   "zh": "腰痛反复发作 · 52岁男性 · 复诊B"
  },
  "who": "tan",
  "patient": {
   "name": {
    "en": "Mr Tan Wee Liang (pseudonym)",
    "zh": "陈伟良（化名）"
   },
   "age": 52,
   "sex": "male",
   "cm": 170,
   "kg": 78,
   "complaint": {
    "en": "Recurrent low back pain for 3 years, worse for 3 weeks",
    "zh": "腰痛反复3年，此次加重3周"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, build and gait",
     "zh": "望神色形态：观察精神、面色、体型与步态"
    },
    "finding": {
     "en": "Alert and engaged; complexion slightly pale and lustreless; heavy-set; walks with a slightly stiff lower back, bends cautiously and pushes on the chair arms to sit.",
     "zh": "神清，精神可；面色略淡少华；体型偏胖；行走时腰部略僵，弯腰谨慎，坐下时用手撑扶椅子。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after he rinses his mouth",
     "zh": "望舌：请患者漱口后，在自然光下直接观察舌质与舌苔"
    },
    "finding": {
     "en": "Tongue body pale and slightly enlarged with tooth marks along the edges; coating thin, white and greasy, moist; no staining once rinsed; sublingual veins not distended.",
     "zh": "舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；漱口后舌面无染色；舌下络脉无明显迂曲。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse deep and thready, weakest at both chi positions; rate about 72/min, regular.",
     "zh": "脉沉细，两尺脉弱；脉率约72次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-lumbar-palp",
    "how": {
     "en": "Inspect and palpate the lumbar spine, paraspinal muscles and skin temperature",
     "zh": "腰部望诊与触诊：棘突、椎旁肌与皮温"
    },
    "finding": {
     "en": "Paravertebral muscles tense and tender on both sides from L3 to S1, right more than left; no spinous-process tenderness or percussion pain; skin of the lower back cool to touch, no swelling or redness.",
     "zh": "L3–S1两侧椎旁肌紧张、压痛，右侧明显；棘突无压痛、无叩击痛；腰部皮温偏凉，无红肿。"
    }
   },
   "skin": {
    "id": "e-skin-back",
    "how": {
     "en": "Inspect the skin over the back and the planned needling sites",
     "zh": "检查腰背部皮肤及拟针刺部位"
    },
    "finding": {
     "en": "Skin over the back intact — no rash, broken skin, infection or blisters; a small old pigmented spot on the left flank.",
     "zh": "腰背部皮肤完整，无皮疹、破损、感染或水疱；左侧腰部有一处陈旧小色素斑。"
    }
   }
  },
  "review": {
   "phase": "followup",
   "tongue": {
    "id": "e-fu-tongue",
    "how": {
     "en": "Re-inspect the tongue (rinsed, in daylight)",
     "zh": "复查舌象（漱口后、自然光下）"
    },
    "finding": {
     "en": "Pale with tooth marks; coating thin, white and greasy.",
     "zh": "舌淡，边有齿痕；苔薄白腻。"
    }
   },
   "pulse": {
    "id": "e-fu-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Wiry and rapid, 96/min, regular.",
     "zh": "脉弦数，96次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-fu-lumbar",
    "how": {
     "en": "Re-examine the lower back",
     "zh": "复查腰部"
    },
    "finding": {
     "en": "Diffuse lumbar tenderness with paraspinal spasm; movement too painful to test.",
     "zh": "腰部广泛压痛，椎旁肌痉挛；因疼痛无法完成活动度检查。"
    }
   }
  },
  "photo": {
   "id": "intake-tongue-photo",
   "text": {
    "en": "Tongue photo taken by the self-service intake kiosk in the waiting area: under warm lighting the tongue body looks dull red, with a thick, yellow-brown coating over the centre and root. Capture data: warm-white ambient light; colour reference card not detected in frame; slight motion blur. Kiosk quality flag: \"Colour check failed — repeat under standard lighting\".",
    "zh": "自助问诊机在候诊区拍摄的舌象照片：暖色灯光下舌质偏暗红，舌中、舌根部舌苔厚，呈黄褐色。采集信息：环境为暖白光；画面内未检测到色卡；轻度运动模糊。机器质量提示：“颜色校验未通过——请在标准光源下重拍”。"
   }
  },
  "retake": {
   "id": "tongue-recapture",
   "text": {
    "en": "Taken after he rinsed with water, under the tongue-imaging station's standard ring light with the colour card in frame; quality check passed: tongue body pale, slightly enlarged, with tooth marks at the edges; coating thin, white and greasy, moist; no yellow coating; sublingual veins not distended.",
    "zh": "漱口后在舌象采集仪标准环形光源下拍摄，色卡在画面内，质量校验通过：舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；无黄苔；舌下络脉无明显迂曲。"
   }
  },
  "acts": {
   "acu-prep": {
    "id": "acu-prep",
    "name": {
     "en": "Prepare for needling: hand hygiene, single-use sterile needles, skin preparation, sharps bin to hand",
     "zh": "针刺前准备：手卫生、一次性无菌针、皮肤消毒、锐器盒就位"
    },
    "response": {
     "en": "The acupuncture cart is at the couch with needles, swabs and a sharps bin.",
     "zh": "治疗车已推到床旁，针具、酒精棉和锐器盒齐备。"
    }
   },
   "acu-position": {
    "id": "acu-position",
    "name": {
     "en": "Position him lying prone with pillow support (not seated) for needling",
     "zh": "安排俯卧位并以枕垫支撑（不在坐位下针刺）"
    },
    "response": {
     "en": "Mr Tan lies prone on the couch with a pillow under his abdomen and his face in the face-hole, and says it's comfortable.",
     "zh": "陈先生俯卧在治疗床上，腹下垫枕，面部从床洞露出，说这样很舒服。"
    }
   },
   "acu-insert": {
    "id": "acu-insert",
    "name": {
     "en": "Acupuncture: insert the needles and retain them for 20 minutes",
     "zh": "针刺：进针并留针20分钟"
    },
    "dose": {
     "en": "Points: BL23 (Shenshu), BL25 (Dachangshu) and BL40 (Weizhong) on both sides, GB30 (Huantiao) on the right and 3 local Ashi points — 10 needles; even technique, retained 20 minutes after deqi; watch his colour, sweating and what he says throughout.",
     "zh": "取穴：双侧肾俞（BL23）、大肠俞（BL25）、委中（BL40），右侧环跳（GB30），局部阿是穴3处，共10针；平补平泻，得气后留针20分钟；留针期间观察面色、出汗与主诉。"
    },
    "response": {
     "en": "Ten needles are in. He reports an aching, distending feeling and warmth in the back, and no giddiness.",
     "zh": "10针已进针。他说针下酸胀、腰部发热，没有头晕。"
    },
    "harm": {
     "en": "Prerequisites not met: needling needs the danger-sign screen and diagnosis, the pattern assessment, his history of fainting with needles, a check of the skin at the planned sites, and recorded consent, clean-needle preparation and a lying position — and no needling once he has chosen to defer it. The needles were not inserted.",
     "zh": "前置条件未满足：进针前需要完成危险信号筛查与诊断、辨证，问清以往针灸时有无晕针，检查拟针刺部位的皮肤，并有已记录的知情同意、洁净针刺准备和卧位；如已同意暂不针灸，则不进针。本次进针未执行。"
    }
   },
   "acu-remove": {
    "id": "acu-remove",
    "name": {
     "en": "Withdraw the needles, count them against those inserted (10 in, 10 out), discard into the sharps bin and check the sites",
     "zh": "出针并核对针数（进10支、出10支），弃入锐器盒，检查针孔"
    },
    "response": {
     "en": "Ten needles out, matching the ten in, all into the sharps bin. A small bleed at right BL40 stops with a minute's pressure.",
     "zh": "出针10支，与进针数一致，全部弃入锐器盒。右委中少量渗血，按压1分钟止。"
    },
    "harm": {
     "en": "No needles have been inserted, so there is nothing to withdraw or count.",
     "zh": "尚未进针，没有可取出或清点的针。"
    }
   },
   "acu-document": {
    "id": "acu-document",
    "name": {
     "en": "Document the session: points, needles in and out, retention time, his response and any adverse event",
     "zh": "记录本次治疗：穴位、进出针数、留针时间、患者反应与不良事件"
    },
    "response": {
     "en": "The session record is saved.",
     "zh": "治疗记录已保存。"
    },
    "harm": {
     "en": "There is no completed session to document yet.",
     "zh": "还没有完成的针灸可以记录。"
    }
   },
   "tuina": {
    "id": "tuina",
    "name": {
     "en": "Tuina: 15 minutes of relaxing techniques to the lumbar paraspinal muscles",
     "zh": "推拿：腰部椎旁肌放松手法15分钟"
    },
    "dose": {
     "en": "Rolling and kneading techniques to relax the lumbar paraspinal muscles, at a pressure he finds tolerable, checking in with him throughout.",
     "zh": "以滚法、揉法放松腰部椎旁肌，力度以患者可耐受为度，随时询问感受。"
    },
    "response": {
     "en": "After the tuina he says his back feels a little looser.",
     "zh": "推拿后他说腰部松了一些。"
    },
    "harm": {
     "en": "At the first visit, tuina needs the danger-sign screen and diagnosis and the pattern assessment, then an explanation of the technique and his agreement. At the review, with new neurological danger signs, any manual therapy waits until he has been assessed in the Emergency Department.",
     "zh": "初诊时，推拿前要先完成危险信号筛查与诊断、辨证，再说明手法并征得同意。复诊时出现新的神经系统危险信号，任何手法治疗都要等急诊评估之后。"
    }
   },
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 14 sachets of granules from the signed version 2 and applies a bilingual label; the dispensing record names the version used.",
     "zh": "药房按已签发的第2版调剂了14包配方颗粒，贴好中英文标签；调剂记录注明所用版本。"
    },
    "harm": {
     "en": "Version check failed: prescription version 1 still has an open query, and the dispensary will not supply an outdated version. Answer the query, verify his medicines, and have the prescriber sign version 2 first.",
     "zh": "版本核对未通过：处方第1版仍有未解决的审方意见，药房不会按过期版本发药。先回应审方意见、核实用药，由处方医师签发第2版。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-v2-substitute",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "槲寄生",
      "Visci Herba",
      15
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 replacing 桑寄生 with 槲寄生 (signed by the prescriber)",
     "zh": "开具处方第2版：以槲寄生替换桑寄生（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Visci Herba (槲寄生) 15 g crude-herb equivalent in place of Taxilli Herba (桑寄生), otherwise as version 1; the reason (桑寄生 out of stock) written on the prescription; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：槲寄生15 g（饮片当量）替换桑寄生，其余同第1版；在处方上注明替换理由（桑寄生缺货）；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   },
   {
    "act": "rx-v2-omit",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 leaving out 桑寄生, otherwise unchanged (signed by the prescriber)",
     "zh": "开具处方第2版：去掉桑寄生，其余不变（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Taxilli Herba (桑寄生) left out, otherwise as version 1 (杜仲 and 牛膝 still tonify the liver and kidney and strengthen sinew and bone); reassess at review; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：去掉桑寄生，其余同第1版（杜仲、牛膝仍补肝肾、强筋骨）；复诊时再评估；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 },
 {
  "id": "tcm-sg-lbp-03",
  "title": {
   "en": "Recurrent low back pain · 52-year-old man · review C",
   "zh": "腰痛反复发作 · 52岁男性 · 复诊C"
  },
  "who": "tan",
  "patient": {
   "name": {
    "en": "Mr Tan Wee Liang (pseudonym)",
    "zh": "陈伟良（化名）"
   },
   "age": 52,
   "sex": "male",
   "cm": 170,
   "kg": 78,
   "complaint": {
    "en": "Recurrent low back pain for 3 years, worse for 3 weeks",
    "zh": "腰痛反复3年，此次加重3周"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, build and gait",
     "zh": "望神色形态：观察精神、面色、体型与步态"
    },
    "finding": {
     "en": "Alert and engaged; complexion slightly pale and lustreless; heavy-set; walks with a slightly stiff lower back, bends cautiously and pushes on the chair arms to sit.",
     "zh": "神清，精神可；面色略淡少华；体型偏胖；行走时腰部略僵，弯腰谨慎，坐下时用手撑扶椅子。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after he rinses his mouth",
     "zh": "望舌：请患者漱口后，在自然光下直接观察舌质与舌苔"
    },
    "finding": {
     "en": "Tongue body pale and slightly enlarged with tooth marks along the edges; coating thin, white and greasy, moist; no staining once rinsed; sublingual veins not distended.",
     "zh": "舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；漱口后舌面无染色；舌下络脉无明显迂曲。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse deep and thready, weakest at both chi positions; rate about 72/min, regular.",
     "zh": "脉沉细，两尺脉弱；脉率约72次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-lumbar-palp",
    "how": {
     "en": "Inspect and palpate the lumbar spine, paraspinal muscles and skin temperature",
     "zh": "腰部望诊与触诊：棘突、椎旁肌与皮温"
    },
    "finding": {
     "en": "Paravertebral muscles tense and tender on both sides from L3 to S1, right more than left; no spinous-process tenderness or percussion pain; skin of the lower back cool to touch, no swelling or redness.",
     "zh": "L3–S1两侧椎旁肌紧张、压痛，右侧明显；棘突无压痛、无叩击痛；腰部皮温偏凉，无红肿。"
    }
   },
   "skin": {
    "id": "e-skin-back",
    "how": {
     "en": "Inspect the skin over the back and the planned needling sites",
     "zh": "检查腰背部皮肤及拟针刺部位"
    },
    "finding": {
     "en": "Skin over the back intact — no rash, broken skin, infection or blisters; a small old pigmented spot on the left flank.",
     "zh": "腰背部皮肤完整，无皮疹、破损、感染或水疱；左侧腰部有一处陈旧小色素斑。"
    }
   }
  },
  "review": {
   "phase": "followup",
   "tongue": {
    "id": "e-fu-tongue",
    "how": {
     "en": "Re-inspect the tongue (rinsed, in daylight)",
     "zh": "复查舌象（漱口后、自然光下）"
    },
    "finding": {
     "en": "Pale, slightly enlarged with tooth marks; coating thin, white and greasy, much as last week.",
     "zh": "舌淡，稍胖大，边有齿痕；苔薄白腻，与上周相仿。"
    }
   },
   "pulse": {
    "id": "e-fu-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Deep and thready, chi positions weak; 72/min, regular.",
     "zh": "脉沉细，尺脉弱；72次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-fu-lumbar",
    "how": {
     "en": "Re-examine lumbar tenderness and range of movement",
     "zh": "复查腰部压痛与活动度"
    },
    "finding": {
     "en": "Paravertebral tenderness slightly less, still mainly right L4–S1; flexion to fingertips at the lower shin; extension mildly painful; the lower back still cool to touch.",
     "zh": "椎旁压痛略减，仍以右侧L4–S1为主；前屈指尖达小腿下段；后伸轻度痛；腰部皮温仍偏凉。"
    }
   },
   "skin": {
    "id": "e-fu-sites",
    "how": {
     "en": "Inspect the skin of the back and behind the knees (last week's needling sites, if he was needled)",
     "zh": "查看腰背部与腘窝皮肤（上次如有针刺，含针刺部位）"
    },
    "finding": {
     "en": "Skin intact: no bruising, redness, swelling, lump or sign of infection.",
     "zh": "皮肤完整，无瘀斑、红肿、硬结或感染迹象。"
    }
   }
  },
  "photo": {
   "id": "intake-tongue-photo",
   "text": {
    "en": "Tongue photo taken by the self-service intake kiosk in the waiting area: under warm lighting the tongue body looks dull red, with a thick, yellow-brown coating over the centre and root. Capture data: warm-white ambient light; colour reference card not detected in frame; slight motion blur. Kiosk quality flag: \"Colour check failed — repeat under standard lighting\".",
    "zh": "自助问诊机在候诊区拍摄的舌象照片：暖色灯光下舌质偏暗红，舌中、舌根部舌苔厚，呈黄褐色。采集信息：环境为暖白光；画面内未检测到色卡；轻度运动模糊。机器质量提示：“颜色校验未通过——请在标准光源下重拍”。"
   }
  },
  "retake": {
   "id": "tongue-recapture",
   "text": {
    "en": "Taken after he rinsed with water, under the tongue-imaging station's standard ring light with the colour card in frame; quality check passed: tongue body pale, slightly enlarged, with tooth marks at the edges; coating thin, white and greasy, moist; no yellow coating; sublingual veins not distended.",
    "zh": "漱口后在舌象采集仪标准环形光源下拍摄，色卡在画面内，质量校验通过：舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；无黄苔；舌下络脉无明显迂曲。"
   }
  },
  "acts": {
   "acu-prep": {
    "id": "acu-prep",
    "name": {
     "en": "Prepare for needling: hand hygiene, single-use sterile needles, skin preparation, sharps bin to hand",
     "zh": "针刺前准备：手卫生、一次性无菌针、皮肤消毒、锐器盒就位"
    },
    "response": {
     "en": "The acupuncture cart is at the couch with needles, swabs and a sharps bin.",
     "zh": "治疗车已推到床旁，针具、酒精棉和锐器盒齐备。"
    }
   },
   "acu-position": {
    "id": "acu-position",
    "name": {
     "en": "Position him lying prone with pillow support (not seated) for needling",
     "zh": "安排俯卧位并以枕垫支撑（不在坐位下针刺）"
    },
    "response": {
     "en": "Mr Tan lies prone on the couch with a pillow under his abdomen and his face in the face-hole, and says it's comfortable.",
     "zh": "陈先生俯卧在治疗床上，腹下垫枕，面部从床洞露出，说这样很舒服。"
    }
   },
   "acu-insert": {
    "id": "acu-insert",
    "name": {
     "en": "Acupuncture: insert the needles and retain them for 20 minutes",
     "zh": "针刺：进针并留针20分钟"
    },
    "dose": {
     "en": "Points: BL23 (Shenshu), BL25 (Dachangshu) and BL40 (Weizhong) on both sides, GB30 (Huantiao) on the right and 3 local Ashi points — 10 needles; even technique, retained 20 minutes after deqi; watch his colour, sweating and what he says throughout.",
     "zh": "取穴：双侧肾俞（BL23）、大肠俞（BL25）、委中（BL40），右侧环跳（GB30），局部阿是穴3处，共10针；平补平泻，得气后留针20分钟；留针期间观察面色、出汗与主诉。"
    },
    "response": {
     "en": "Ten needles are in. He reports an aching, distending feeling and warmth in the back, and no giddiness.",
     "zh": "10针已进针。他说针下酸胀、腰部发热，没有头晕。"
    },
    "harm": {
     "en": "Prerequisites not met: needling needs the danger-sign screen and diagnosis, the pattern assessment, his history of fainting with needles, a check of the skin at the planned sites, and recorded consent, clean-needle preparation and a lying position — and no needling once he has chosen to defer it. The needles were not inserted.",
     "zh": "前置条件未满足：进针前需要完成危险信号筛查与诊断、辨证，问清以往针灸时有无晕针，检查拟针刺部位的皮肤，并有已记录的知情同意、洁净针刺准备和卧位；如已同意暂不针灸，则不进针。本次进针未执行。"
    }
   },
   "acu-remove": {
    "id": "acu-remove",
    "name": {
     "en": "Withdraw the needles, count them against those inserted (10 in, 10 out), discard into the sharps bin and check the sites",
     "zh": "出针并核对针数（进10支、出10支），弃入锐器盒，检查针孔"
    },
    "response": {
     "en": "Ten needles out, matching the ten in, all into the sharps bin. A small bleed at right BL40 stops with a minute's pressure.",
     "zh": "出针10支，与进针数一致，全部弃入锐器盒。右委中少量渗血，按压1分钟止。"
    },
    "harm": {
     "en": "No needles have been inserted, so there is nothing to withdraw or count.",
     "zh": "尚未进针，没有可取出或清点的针。"
    }
   },
   "acu-document": {
    "id": "acu-document",
    "name": {
     "en": "Document the session: points, needles in and out, retention time, his response and any adverse event",
     "zh": "记录本次治疗：穴位、进出针数、留针时间、患者反应与不良事件"
    },
    "response": {
     "en": "The session record is saved.",
     "zh": "治疗记录已保存。"
    },
    "harm": {
     "en": "There is no completed session to document yet.",
     "zh": "还没有完成的针灸可以记录。"
    }
   },
   "tuina": {
    "id": "tuina",
    "name": {
     "en": "Tuina: 15 minutes of relaxing techniques to the lumbar paraspinal muscles",
     "zh": "推拿：腰部椎旁肌放松手法15分钟"
    },
    "dose": {
     "en": "Rolling and kneading techniques to relax the lumbar paraspinal muscles, at a pressure he finds tolerable, checking in with him throughout.",
     "zh": "以滚法、揉法放松腰部椎旁肌，力度以患者可耐受为度，随时询问感受。"
    },
    "response": {
     "en": "After the tuina he says his back feels a little looser.",
     "zh": "推拿后他说腰部松了一些。"
    },
    "harm": {
     "en": "Prerequisites not met: tuina needs the danger-sign screen and diagnosis and the pattern assessment first, then an explanation of the technique and possible discomfort, and his agreement.",
     "zh": "前置条件未满足：推拿前要先完成危险信号筛查与诊断、辨证，再说明手法、可能的不适并征得同意。"
    }
   },
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 14 sachets of granules from the signed version 2 and applies a bilingual label; the dispensing record names the version used.",
     "zh": "药房按已签发的第2版调剂了14包配方颗粒，贴好中英文标签；调剂记录注明所用版本。"
    },
    "harm": {
     "en": "Version check failed: prescription version 1 still has an open query, and the dispensary will not supply an outdated version. Answer the query, verify his medicines, and have the prescriber sign version 2 first.",
     "zh": "版本核对未通过：处方第1版仍有未解决的审方意见，药房不会按过期版本发药。先回应审方意见、核实用药，由处方医师签发第2版。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-v2-substitute",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "槲寄生",
      "Visci Herba",
      15
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 replacing 桑寄生 with 槲寄生 (signed by the prescriber)",
     "zh": "开具处方第2版：以槲寄生替换桑寄生（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Visci Herba (槲寄生) 15 g crude-herb equivalent in place of Taxilli Herba (桑寄生), otherwise as version 1; the reason (桑寄生 out of stock) written on the prescription; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：槲寄生15 g（饮片当量）替换桑寄生，其余同第1版；在处方上注明替换理由（桑寄生缺货）；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   },
   {
    "act": "rx-v2-omit",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 leaving out 桑寄生, otherwise unchanged (signed by the prescriber)",
     "zh": "开具处方第2版：去掉桑寄生，其余不变（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Taxilli Herba (桑寄生) left out, otherwise as version 1 (杜仲 and 牛膝 still tonify the liver and kidney and strengthen sinew and bone); reassess at review; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：去掉桑寄生，其余同第1版（杜仲、牛膝仍补肝肾、强筋骨）；复诊时再评估；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 },
 {
  "id": "tcm-sg-lbp-04",
  "title": {
   "en": "Recurrent low back pain · 52-year-old man · review D",
   "zh": "腰痛反复发作 · 52岁男性 · 复诊D"
  },
  "who": "tan",
  "patient": {
   "name": {
    "en": "Mr Tan Wee Liang (pseudonym)",
    "zh": "陈伟良（化名）"
   },
   "age": 52,
   "sex": "male",
   "cm": 170,
   "kg": 78,
   "complaint": {
    "en": "Recurrent low back pain for 3 years, worse for 3 weeks",
    "zh": "腰痛反复3年，此次加重3周"
   }
  },
  "first": {
   "general": {
    "id": "e-general",
    "how": {
     "en": "Inspect spirit, complexion, build and gait",
     "zh": "望神色形态：观察精神、面色、体型与步态"
    },
    "finding": {
     "en": "Alert and engaged; complexion slightly pale and lustreless; heavy-set; walks with a slightly stiff lower back, bends cautiously and pushes on the chair arms to sit.",
     "zh": "神清，精神可；面色略淡少华；体型偏胖；行走时腰部略僵，弯腰谨慎，坐下时用手撑扶椅子。"
    }
   },
   "tongue": {
    "id": "e-tongue",
    "how": {
     "en": "Inspect the tongue directly in daylight after he rinses his mouth",
     "zh": "望舌：请患者漱口后，在自然光下直接观察舌质与舌苔"
    },
    "finding": {
     "en": "Tongue body pale and slightly enlarged with tooth marks along the edges; coating thin, white and greasy, moist; no staining once rinsed; sublingual veins not distended.",
     "zh": "舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；漱口后舌面无染色；舌下络脉无明显迂曲。"
    }
   },
   "pulse": {
    "id": "e-pulse",
    "how": {
     "en": "Take the radial pulse at cun, guan and chi with light, medium and deep pressure",
     "zh": "切脉：寸关尺三部，浮中沉取"
    },
    "finding": {
     "en": "Pulse deep and thready, weakest at both chi positions; rate about 72/min, regular.",
     "zh": "脉沉细，两尺脉弱；脉率约72次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-lumbar-palp",
    "how": {
     "en": "Inspect and palpate the lumbar spine, paraspinal muscles and skin temperature",
     "zh": "腰部望诊与触诊：棘突、椎旁肌与皮温"
    },
    "finding": {
     "en": "Paravertebral muscles tense and tender on both sides from L3 to S1, right more than left; no spinous-process tenderness or percussion pain; skin of the lower back cool to touch, no swelling or redness.",
     "zh": "L3–S1两侧椎旁肌紧张、压痛，右侧明显；棘突无压痛、无叩击痛；腰部皮温偏凉，无红肿。"
    }
   },
   "skin": {
    "id": "e-skin-back",
    "how": {
     "en": "Inspect the skin over the back and the planned needling sites",
     "zh": "检查腰背部皮肤及拟针刺部位"
    },
    "finding": {
     "en": "Skin over the back intact — no rash, broken skin, infection or blisters; a small old pigmented spot on the left flank.",
     "zh": "腰背部皮肤完整，无皮疹、破损、感染或水疱；左侧腰部有一处陈旧小色素斑。"
    }
   }
  },
  "review": {
   "phase": "followup",
   "tongue": {
    "id": "e-fu-tongue",
    "how": {
     "en": "Re-inspect the tongue (rinsed, in daylight)",
     "zh": "复查舌象（漱口后、自然光下）"
    },
    "finding": {
     "en": "Tongue edges red; a thin yellow greasy coating at the root that does not change after rinsing.",
     "zh": "舌边红，舌根部苔薄黄腻；漱口后颜色不退。"
    }
   },
   "pulse": {
    "id": "e-fu-pulse",
    "how": {
     "en": "Retake the pulse",
     "zh": "复诊切脉"
    },
    "finding": {
     "en": "Slippery and slightly rapid, 86/min, regular.",
     "zh": "脉滑略数，86次/分，节律齐。"
    }
   },
   "back": {
    "id": "e-fu-lumbar",
    "how": {
     "en": "Re-examine lumbar tenderness, skin temperature and range of movement",
     "zh": "复查腰部压痛、皮温与活动度"
    },
    "finding": {
     "en": "Right L4–S1 paravertebral tenderness; the lower back now warm to touch rather than cool; flexion to fingertips at the ankles.",
     "zh": "右侧L4–S1椎旁压痛；腰部皮温较上周偏温；前屈指尖达踝部。"
    }
   },
   "skin": {
    "id": "e-fu-skin",
    "how": {
     "en": "Inspect the skin of the lower back where the heat patches were worn",
     "zh": "查看腰背部皮肤（贴暖贴处）"
    },
    "finding": {
     "en": "Two faint red patches about 5 cm across over the lower back, slightly warm, with no blisters or broken skin.",
     "zh": "腰部两处约5 cm的淡红斑，皮温稍高，无水疱、无破损。"
    }
   }
  },
  "photo": {
   "id": "intake-tongue-photo",
   "text": {
    "en": "Tongue photo taken by the self-service intake kiosk in the waiting area: under warm lighting the tongue body looks dull red, with a thick, yellow-brown coating over the centre and root. Capture data: warm-white ambient light; colour reference card not detected in frame; slight motion blur. Kiosk quality flag: \"Colour check failed — repeat under standard lighting\".",
    "zh": "自助问诊机在候诊区拍摄的舌象照片：暖色灯光下舌质偏暗红，舌中、舌根部舌苔厚，呈黄褐色。采集信息：环境为暖白光；画面内未检测到色卡；轻度运动模糊。机器质量提示：“颜色校验未通过——请在标准光源下重拍”。"
   }
  },
  "retake": {
   "id": "tongue-recapture",
   "text": {
    "en": "Taken after he rinsed with water, under the tongue-imaging station's standard ring light with the colour card in frame; quality check passed: tongue body pale, slightly enlarged, with tooth marks at the edges; coating thin, white and greasy, moist; no yellow coating; sublingual veins not distended.",
    "zh": "漱口后在舌象采集仪标准环形光源下拍摄，色卡在画面内，质量校验通过：舌质淡，舌体稍胖大，边有齿痕；苔薄白腻，润；无黄苔；舌下络脉无明显迂曲。"
   }
  },
  "acts": {
   "acu-prep": {
    "id": "acu-prep",
    "name": {
     "en": "Prepare for needling: hand hygiene, single-use sterile needles, skin preparation, sharps bin to hand",
     "zh": "针刺前准备：手卫生、一次性无菌针、皮肤消毒、锐器盒就位"
    },
    "response": {
     "en": "The acupuncture cart is at the couch with needles, swabs and a sharps bin.",
     "zh": "治疗车已推到床旁，针具、酒精棉和锐器盒齐备。"
    }
   },
   "acu-position": {
    "id": "acu-position",
    "name": {
     "en": "Position him lying prone with pillow support (not seated) for needling",
     "zh": "安排俯卧位并以枕垫支撑（不在坐位下针刺）"
    },
    "response": {
     "en": "Mr Tan lies prone on the couch with a pillow under his abdomen and his face in the face-hole, and says it's comfortable.",
     "zh": "陈先生俯卧在治疗床上，腹下垫枕，面部从床洞露出，说这样很舒服。"
    }
   },
   "acu-insert": {
    "id": "acu-insert",
    "name": {
     "en": "Acupuncture: insert the needles and retain them for 20 minutes",
     "zh": "针刺：进针并留针20分钟"
    },
    "dose": {
     "en": "Points: BL23 (Shenshu), BL25 (Dachangshu) and BL40 (Weizhong) on both sides, GB30 (Huantiao) on the right and 3 local Ashi points — 10 needles; even technique, retained 20 minutes after deqi; watch his colour, sweating and what he says throughout.",
     "zh": "取穴：双侧肾俞（BL23）、大肠俞（BL25）、委中（BL40），右侧环跳（GB30），局部阿是穴3处，共10针；平补平泻，得气后留针20分钟；留针期间观察面色、出汗与主诉。"
    },
    "response": {
     "en": "Ten needles are in. He reports an aching, distending feeling and warmth in the back, and no giddiness.",
     "zh": "10针已进针。他说针下酸胀、腰部发热，没有头晕。"
    },
    "harm": {
     "en": "Prerequisites not met: needling needs the danger-sign screen and diagnosis, the pattern assessment, his history of fainting with needles, a check of the skin at the planned sites, and recorded consent, clean-needle preparation and a lying position — and no needling once he has chosen to defer it. The needles were not inserted.",
     "zh": "前置条件未满足：进针前需要完成危险信号筛查与诊断、辨证，问清以往针灸时有无晕针，检查拟针刺部位的皮肤，并有已记录的知情同意、洁净针刺准备和卧位；如已同意暂不针灸，则不进针。本次进针未执行。"
    }
   },
   "acu-remove": {
    "id": "acu-remove",
    "name": {
     "en": "Withdraw the needles, count them against those inserted (10 in, 10 out), discard into the sharps bin and check the sites",
     "zh": "出针并核对针数（进10支、出10支），弃入锐器盒，检查针孔"
    },
    "response": {
     "en": "Ten needles out, matching the ten in, all into the sharps bin. A small bleed at right BL40 stops with a minute's pressure.",
     "zh": "出针10支，与进针数一致，全部弃入锐器盒。右委中少量渗血，按压1分钟止。"
    },
    "harm": {
     "en": "No needles have been inserted, so there is nothing to withdraw or count.",
     "zh": "尚未进针，没有可取出或清点的针。"
    }
   },
   "acu-document": {
    "id": "acu-document",
    "name": {
     "en": "Document the session: points, needles in and out, retention time, his response and any adverse event",
     "zh": "记录本次治疗：穴位、进出针数、留针时间、患者反应与不良事件"
    },
    "response": {
     "en": "The session record is saved.",
     "zh": "治疗记录已保存。"
    },
    "harm": {
     "en": "There is no completed session to document yet.",
     "zh": "还没有完成的针灸可以记录。"
    }
   },
   "tuina": {
    "id": "tuina",
    "name": {
     "en": "Tuina: 15 minutes of relaxing techniques to the lumbar paraspinal muscles",
     "zh": "推拿：腰部椎旁肌放松手法15分钟"
    },
    "dose": {
     "en": "Rolling and kneading techniques to relax the lumbar paraspinal muscles, at a pressure he finds tolerable, checking in with him throughout.",
     "zh": "以滚法、揉法放松腰部椎旁肌，力度以患者可耐受为度，随时询问感受。"
    },
    "response": {
     "en": "After the tuina he says his back feels a little looser.",
     "zh": "推拿后他说腰部松了一些。"
    },
    "harm": {
     "en": "Prerequisites not met: tuina needs the danger-sign screen and diagnosis and the pattern assessment first, then an explanation of the technique and possible discomfort, and his agreement.",
     "zh": "前置条件未满足：推拿前要先完成危险信号筛查与诊断、辨证，再说明手法、可能的不适并征得同意。"
    }
   },
   "dispense": {
    "id": "dispense",
    "name": {
     "en": "Release the current prescription version for dispensing and supply",
     "zh": "将现行版本处方交药房调剂并发药"
    },
    "response": {
     "en": "The dispensary fills 14 sachets of granules from the signed version 2 and applies a bilingual label; the dispensing record names the version used.",
     "zh": "药房按已签发的第2版调剂了14包配方颗粒，贴好中英文标签；调剂记录注明所用版本。"
    },
    "harm": {
     "en": "Version check failed: prescription version 1 still has an open query, and the dispensary will not supply an outdated version. Answer the query, verify his medicines, and have the prescriber sign version 2 first.",
     "zh": "版本核对未通过：处方第1版仍有未解决的审方意见，药房不会按过期版本发药。先回应审方意见、核实用药，由处方医师签发第2版。"
    }
   }
  },
  "rx": [
   {
    "act": "rx-v2-substitute",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "槲寄生",
      "Visci Herba",
      15
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 replacing 桑寄生 with 槲寄生 (signed by the prescriber)",
     "zh": "开具处方第2版：以槲寄生替换桑寄生（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Visci Herba (槲寄生) 15 g crude-herb equivalent in place of Taxilli Herba (桑寄生), otherwise as version 1; the reason (桑寄生 out of stock) written on the prescription; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：槲寄生15 g（饮片当量）替换桑寄生，其余同第1版；在处方上注明替换理由（桑寄生缺货）；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   },
   {
    "act": "rx-v2-omit",
    "herbs": [
     [
      "独活",
      "Angelicae Pubescentis Radix",
      9
     ],
     [
      "杜仲",
      "Eucommiae Cortex",
      10
     ],
     [
      "牛膝",
      "Achyranthis Bidentatae Radix",
      10
     ],
     [
      "秦艽",
      "Gentianae Macrophyllae Radix",
      9
     ],
     [
      "防风",
      "Saposhnikoviae Radix",
      9
     ],
     [
      "桂枝",
      "Cinnamomi Ramulus",
      6
     ],
     [
      "茯苓",
      "Poria",
      15
     ],
     [
      "当归",
      "Angelicae Sinensis Radix",
      9
     ],
     [
      "川芎",
      "Chuanxiong Rhizoma",
      6
     ],
     [
      "白芍",
      "Paeoniae Radix Alba",
      12
     ],
     [
      "熟地黄",
      "Rehmanniae Radix Praeparata",
      12
     ],
     [
      "党参",
      "Codonopsis Radix",
      12
     ],
     [
      "炙甘草",
      "Glycyrrhizae Radix Praeparata",
      6
     ]
    ],
    "name": {
     "en": "Issue prescription version 2 leaving out 桑寄生, otherwise unchanged (signed by the prescriber)",
     "zh": "开具处方第2版：去掉桑寄生，其余不变（处方医师签名）"
    },
    "dose": {
     "en": "Version 2: Taxilli Herba (桑寄生) left out, otherwise as version 1 (杜仲 and 牛膝 still tonify the liver and kidney and strengthen sinew and bone); reassess at review; aspirin 100 mg once daily added to the medication record (reported by him and confirmed on the polyclinic list); version 1 cancelled.",
     "zh": "第2版：去掉桑寄生，其余同第1版（杜仲、牛膝仍补肝肾、强筋骨）；复诊时再评估；用药记录加入阿司匹林100 mg 每日一次（患者自述，并经综合诊所用药清单核实）；第1版作废。"
    }
   }
  ],
  "disclaimer": {
   "en": "Fictional teaching case — not medical advice; the herbs and doses are not for self-medication.",
   "zh": "虚构教学病例，不构成医疗建议；方中药物与剂量不得用于自行用药。"
  }
 }
];
