# 全片视觉风格库 · 初稿（style-library-draft v0.1）

> 用途：为 Kling 4.5 Preview 短片生产提供「美术正典 → 风格尾巴」的选型手册。每条风格的英文风格尾巴（style tail）设计为**逐字复制进 prompt** 的锚定段——按项目铁律，凡未写进 prompt 的视觉决定都会漂移。
> 实测依据：标注 ⭐ 的风格已在样张/样片实测过；其余为影视史/美术史成体体系、社区公认叫法的风格，**均未生造**，但未经本项目样张验证。
> 评审维度约定：**细节呈现**（材质、纹理、边缘信息的可辨度）/ **光影质感**（光的方向性、氛围、明暗过渡质量）/ **画面纯净度**（噪点、脏斑、崩坏、文字伪影的少与多）。强=该风格天然放大此维度，弱=天然吃亏，中=中性可后期补偿。

---

## 一、风格选择的分类学（如何组合扩展而不重复计数）

一个「风格」不是单一标签，而是 **4 个正交维度的组合**。本库只把「组合后已被影视史/美术史命名」的条目收录为独立风格；其余组合按变体（variant）处理，不单独计数：

1. **渲染基底（Base）**——画面的物理来源：实拍感 / 2D 手绘 / 3D 渲染 / 定格实物 / 绘画媒介。这是计数单位，一条基底+一组锚定词=一条风格。
2. **艺术运动或年代质感（Period）**——叠加在基底上的历史滤镜：如基底=实拍感，Period=1970s 柯达反转片 → 「70s 犯罪片质感」；基底=水墨，Period=赛博朋克霓虹 → 「水墨赛博」变体。
3. **类型题材（Genre）**——叙事侧的装饰词（西部、黑色侦探、神话志怪），只影响道具/服装/场景正典，不影响渲染基底，**永远不单独计数**。
4. **光照方案（Lighting）**——伦勃朗光、逆光剪影、霓虹冷暖对撞等，可跨风格移植；写进常量块的光线规则，也不单独计数。

**组合规则**：
- 计数只发生在「基底 × 已命名 Period」这一层；Genre 与 Lighting 的叠加写入该项目的常量块，不改风格库名册；
- 变体在样张实测通过**之前**一律写作「X × Y 变体」，实测通过并稳定复现后才可升格为独立条目；
- 同一条风格尾巴内禁止出现两个互相冲突的渲染基底（如 photoreal + Pixar 渲染同句出现——模型会取折中且不稳定）；
- 风格尾巴只锚定「渲染、材质、光线、色彩、颗粒」，**不写**题材名词（角色/道具/场景归正典管），否则会与常量块打架。

---

## 二、写实电影系（Photoreal & Cinematic Realism）

基底：实拍摄影感。共同锚定方向：真实镜头语言、自然材质、胶片/传感器颗粒。

### 1. 写实电影感 ⭐实测（写实电影感/暗黑神话样张通过）
- **英文名**：Photoreal Cinematic
- **定义**：当代数字电影摄影的通用写实质感，默认叙事片观感。
- **英文风格尾巴**：`photorealistic cinematic look, shot on ARRI Alexa with 40mm anamorphic lens, natural volumetric lighting with motivated key light, true-to-life skin and material textures, shallow depth of field, subtle film grain, high dynamic range, muted realistic color grade`
- **适合**：几乎所有叙事题材；暗黑神话、现实主义剧情、广告级质感。**不适合**：强风格化卡通、平面插画叙事。
- **评审维度**：细节呈现=强 / 光影质感=强 / 画面纯净度=中（写实渲染偶发皮肤与手部崩坏，需 QC 盯防）。

### 2. 纪录片手持写实
- **英文名**：Documentary Vérité / Handheld Realism
- **定义**：直接电影传统的手持跟拍观感，呼吸感构图与现场光。
- **英文风格尾巴**：`documentary cinéma vérité style, handheld camera with natural micro-shake, available light only, slightly imperfect framing, authentic worn textures and real-world grime, neutral broadcast color, minimal grade, mild sensor noise`
- **适合**：伪纪实、社会题材、灾后/废墟、「目击者视角」叙事。**不适合**：史诗奇观、精构对称美学。
- **评审维度**：细节呈现=强（脏旧材质加分）/ 光影质感=中（现场光平淡）/ 画面纯净度=中（噪点偏高但属风格内）。

### 3. 经典黑色电影
- **英文名**：Film Noir
- **定义**：1940 年代美国黑白犯罪片的硬光阴影体系。
- **英文风格尾巴**：`classic 1940s film noir, black-and-white monochrome, hard low-key lighting with venetian-blind shadows, deep chiaroscuro, wet asphalt reflections, cigarette smoke in light beams, heavy silver-halide film grain, 4:3 framing`
- **适合**：侦探、犯罪、背叛与都市夜戏。**不适合**：明亮童话、高饱和幻想。
- **评审维度**：细节呈现=中（黑白压缩色彩信息）/ 光影质感=强（阴影即主角）/ 画面纯净度=强（大块黑场掩盖局部瑕疵）。

### 4. 现代新黑色
- **英文名**：Neo-Noir
- **定义**：彩色时代的黑色电影，如《亡命驾驶》式的霓虹+夜色+留白。
- **英文风格尾巴**：`modern neo-noir, moody nocturnal palette of teal shadow and sodium-amber highlights, rain-slick streets with neon reflections, single motivated practical lights, long lens compression, anamorphic flares, fine 35mm grain, restrained cool color grade`
- **适合**：都市罪案、孤胆主角、追车夜戏。**不适合**：日间田园、低龄向。
- **评审维度**：细节呈现=中（夜景暗部吃细节）/ 光影质感=强 / 画面纯净度=中（暗部噪点需盯防）。

### 5. 意大利新现实主义
- **英文名**：Italian Neorealism
- **定义**：战后天台与街头的实景、非职业演员式朴素影像。
- **英文风格尾巴**：`Italian neorealism, postwar urban streets shot on location, flat natural daylight, desaturated earth-tone palette, plain unglamorous wardrobe, worn stone and plaster textures, coarse 16mm grain, no stylization, observant wide framing`
- **适合**：底层生活、儿童视角、时代苦难叙事。**不适合**：超自然、类型片奇观。
- **评审维度**：细节呈现=强（真实破旧质感）/ 光影质感=弱（平光为主）/ 画面纯净度=强。

### 6. 法国新浪潮
- **英文名**：French New Wave
- **定义**：跳切、街头、自然光的作者电影青春气。
- **英文风格尾巴**：`French New Wave style, black-and-white with occasional blown highlights, jump-cut friendly loose staging, Parisian streets in natural light, casual youthful wardrobe, handheld energy, visible 35mm grain, breezy jazz-clip pacing`
- **适合**：青春、爱情小品、都市漫游。**不适合**：重特效、严密世界观。
- **评审维度**：细节呈现=中 / 光影质感=中 / 画面纯净度=中（跳切与粗颗粒是风格本体，QC 需区分缺陷与风格）。

### 7. 伪纪录发现影像
- **英文名**：Found Footage
- **定义**：「当事设备拍下」的粗糙影像，恐怖与灾难题材利器。
- **英文风格尾巴**：`found footage aesthetic, consumer camcorder look with on-camera light, harsh direct flash falloff, low-light noise and smearing, accidental framing, timestamp-free clean lens (no burned-in text), shaky handheld motion, muddy shadows`
- **适合**：恐怖、悬疑、都市传说、「真实事件」。**不适合**：抒情、史诗、精致美术展示。
- **评审维度**：细节呈现=弱（刻意劣化）/ 光影质感=弱到中 / 画面纯净度=弱（噪点即卖点，但模型易顺手生成乱码文字——必须禁令「无烧入文字」）。

### 8. 伪纪录片
- **英文名**：Mockumentary
- **定义**：电视纪录片机位+采访打光的喜剧性正经感。
- **英文风格尾巴**：`mockumentary style, multi-cam television documentary look, flat interview lighting with soft key and subtle fill, neutral office and street interiors, matter-of-fact framing, broadcast-safe colors, light video noise, static tripod shots alternating with handheld`
- **适合**：职场喜剧、小镇群像、恶搞百科题材。**不适合**：动作奇观。
- **评审维度**：细节呈现=中 / 光影质感=中（访谈平光）/ 画面纯净度=强。

---

## 三、动画系（Animation）

基底：2D 手绘、3D 渲染、定格实物。

### 9. 九零年代日本赛璐璐动画
- **英文名**：1990s Cel Anime
- **定义**：赛璐璐分层的日式剧场版动画质感，硬阴影与实色填充。
- **英文风格尾巴**：`1990s Japanese cel animation, hand-painted cel look with crisp line art, two-tone hard shadows, painted matte backgrounds in gouache, retro anime color palette with film-bounce warmth, subtle 24fps stepped motion feel, slight VHS-era softness, no digital gradients`
- **适合**：热血、机甲、都市怪谈、怀旧题材。**不适合**：写实纪实。
- **评审维度**：细节呈现=中（实色块弱化微纹理）/ 光影质感=中（硬阴影风格化）/ 画面纯净度=强（线条干净）。

### 10. 吉卜力式水彩手绘
- **英文名**：Ghibli-esque Watercolor Animation
- **定义**：宫崎骏/吉卜力工作室式的温润水彩背景与柔和角色（公认叫法）。
- **英文风格尾巴**：`Ghibli-esque hand-drawn animation, soft watercolor and gouache painted backgrounds, gentle pastel-warm palette, cumulus clouds with painterly edges, clean rounded character line art, diffused natural sunlight, lush hand-painted vegetation, nostalgic warmth`
- **适合**：自然、成长、田园、飞行与风的主题。**不适合**：硬派犯罪、血腥恐怖。
- **评审维度**：细节呈现=中（笔触柔化锐利细节）/ 光影质感=强（柔光通透）/ 画面纯净度=强。

### 11. 皮克斯式 3D 卡通 ⭐实测（皮克斯式3D卡通样张通过）
- **英文名**：Pixar-style 3D Cartoon
- **定义**：次表面散射皮肤、夸张比例、电影级 GI 光照的美式全 CG 卡通。
- **英文风格尾巴**：`Pixar-style 3D cartoon, stylized character proportions with big expressive eyes, subsurface-scattering skin, soft global illumination with color-bouncing bounce light, groomed fur and hair simulation, saturated but tasteful color palette, smooth clean render, cinematic depth of field`
- **适合**：合家欢、萌宠、情感小品。**不适合**：写实惊悚、粗粝废土。
- **评审维度**：细节呈现=中（风格化简化）/ 光影质感=强 / 画面纯净度=强（渲染干净，但 beware 手指与牙列崩坏）。

### 12. 油画感 3D 渲染
- **英文名**：Painterly 3D（Arcane-style painterly render，公认叫法）
- **定义**：3D 基底上叠手绘笔触纹理的渲染路线（《双城之战》开创的工业化路线）。
- **英文风格尾巴**：`painterly 3D render in the Arcane style, visible brush-stroke textures over sculpted forms, sculpted painterly faces with hand-painted shading, rich saturated complementary palette, dramatic rim light and volumetric shafts, textured surfaces holding impasto-like edges, cinematic depth of field`
- **适合**：奇幻史诗、双城对峙、强情绪戏剧。**不适合**：极简静物、纪实。
- **评审维度**：细节呈现=强（笔触纹理即细节）/ 光影质感=强 / 画面纯净度=中（笔触噪声天生偏高，需在常量块锁死笔触方向）。

### 13. 卡通描边 3D 渲染
- **英文名**：Cel-shaded 3D（Toon Shader）
- **定义**：3D 模型套 2D 色阶与外描边的渲染方案（《无头骑士异闻录》游戏、番剧惯用）。
- **英文风格尾巴**：`cel-shaded 3D, toon shader with three-band color stepping, bold clean outline pass, flat shadow shapes hugging form, saturated flat color fills, minimal ambient occlusion, crisp stylized highlights, no photoreal textures`
- **适合**：游戏改编感、少年冒险、节奏快的动作戏。**不适合**：写实、油画情绪戏。
- **评审维度**：细节呈现=弱到中（刻意平面化）/ 光影质感=中（色阶化）/ 画面纯净度=强。

### 14. 迪士尼复兴期 2D 手绘
- **英文名**：Disney Renaissance 2D
- **定义**：《小美人鱼》至《泰山》间的美式手绘剧场动画体系。
- **英文风格尾巴**：`Disney Renaissance era hand-drawn animation, fluid squash-and-stretch character animation, clean confident ink lines with rich cel-painted fills, glowing soft backlight on hair and silhouettes, lush multiplane-depth backgrounds, warm storybook palette`
- **适合**：音乐性童话、动物拟人、歌舞桥段。**不适合**：硬科幻、纪实。
- **评审维度**：细节呈现=中 / 光影质感=强（招牌逆光轮廓光）/ 画面纯净度=强。

### 15. 明线漫画风
- **英文名**：Ligne Claire（《丁丁历险记》埃尔热体系，公认叫法）
- **定义**：均匀粗细墨线+平涂色块的欧陆经典漫画风。
- **英文风格尾巴**：`ligne claire comic style, uniform-weight ink outlines, flat fills without hatching or gradients, muted realistic color palette, detailed but clean architectural backgrounds, even daylight, 1950s European comic panel framing`
- **适合**：冒险旅行、侦探解谜、复古题材。**不适合**：需要氛围暗部的悬疑恐怖。
- **评审维度**：细节呈现=中（背景细节多但线条简化）/ 光影质感=弱（无影平光）/ 画面纯净度=强。

### 16. 定格木偶动画
- **英文名**：Stop-motion Puppet Animation（Laika 系，公认叫法）
- **定义**：真实木偶逐格拍摄，保留指纹与毛毡质感的偶片观感。
- **英文风格尾巴**：`stop-motion puppet animation, handcrafted ball-and-s articulated puppets with visible felt, latex and wire textures, subtle animator fingerprints, slightly stepped 12fps on twos motion, miniature set with shallow tilt-shift depth, practical miniature lighting`
- **适合**：暗黑童话、怪奇温情、手工感题材。**不适合**：高速动作、大场面战争。
- **评审维度**：细节呈现=强（材质指纹级细节）/ 光影质感=强（实拍微缩灯光）/ 画面纯净度=中（模型易把「定格」理解成抖动伪影，需在常量块定义步进感）。

### 17. 粘土动画
- **英文名**：Claymation（阿德曼 Aardman 体系，公认叫法）
- **定义**：塑形粘土偶的圆润笨拙感与指纹保留。
- **英文风格尾巴**：`claymation, Plasticine clay characters with thumbprint surface texture, rounded chunky proportions, slightly wobbly stop-motion motion, bright even practical lighting, handmade miniature sets, cheerful saturated palette`
- **适合**：喜剧、小人物故事、合家欢。**不适合**：严肃悲剧、写实暴力。
- **评审维度**：细节呈现=中（粘土本身低细节）/ 光影质感=中 / 画面纯净度=强。

### 18. 剪影剪纸动画
- **英文名**：Silhouette Cut-out Animation（洛特·赖尼格 Lotte Reiniger 传统，公认叫法）
- **定义**：纯剪影人物+镂空背景的平面动画鼻祖形态。
- **英文风格尾巴**：`silhouette cut-out animation in the Lotte Reiniger tradition, pure black articulated paper silhouettes, ornate lace-like cut backgrounds in warm parchment tones, flat frontal lighting with a single glowing focal color, delicate scissor-cut edge detail`
- **适合**：童话、寓言、神话传说、片头段。**不适合**：需要角色表情细节的对话戏。
- **评审维度**：细节呈现=中（剪影内部无细节）/ 光影质感=强（光即构图）/ 画面纯净度=强。

---

## 四、艺术运动与绘画媒介系（Art Movements & Painting Media）

基底：静态绘画媒介的「活化」。

### 19. 巴洛克明暗对照法
- **英文名**：Baroque Chiaroscuro（卡拉瓦乔 Caravaggio 体系）
- **定义**：深黑背景中一束硬光雕刻主体的戏剧性油画光。
- **英文风格尾巴**：`Baroque chiaroscuro oil painting in the manner of Caravaggio, single hard raking key light from upper left, near-black tenebrist background, wet-look highlights on skin and metal, deep umber and crimson palette, visible canvas weave and oil glaze texture, staged theatrical tableau framing`
- **适合**：宗教/神话戏剧、审讯与背叛、单主体强情绪。**不适合**：明亮户外群戏、快节奏动作。
- **评审维度**：细节呈现=中（暗部吞细节）/ 光影质感=极强 / 画面纯净度=强。

### 20. 荷兰黄金静物与肖像
- **英文名**：Dutch Golden Age Painting（伦勃朗光 Rembrandt lighting）
- **定义**：暖棕调、柔和侧窗光、静物级材质刻画的 17 世纪荷兰油画。
- **英文风格尾巴**：`Dutch Golden Age oil painting, Rembrandt lighting with soft window key and gentle falloff, warm amber-and-umber palette, hyper-detailed still-life material rendering of fabric, pewter, bread and leather, glazed shadow depth, fine craquelure texture`
- **适合**：静物叙事、匠人题材、室内年代戏。**不适合**：高动态追逐戏。
- **评审维度**：细节呈现=极强 / 光影质感=强 / 画面纯净度=强。

### 21. 印象派
- **英文名**：Impressionism（莫奈体系）
- **定义**：碎笔触捕捉光色瞬间的户外绘画传统。
- **英文风格尾巴**：`Impressionist painting in the manner of Monet, short broken brushstrokes, optical color mixing with violet shadows and warm highlights, soft dissolved edges, plein-air daylight shimmer, water reflections with dappled light, no hard outlines`
- **适合**：风景、四季、水乡、回忆滤镜。**不适合**：依赖清晰道具的叙事（道具时间线会失真）。
- **评审维度**：细节呈现=弱（笔触即目的）/ 光影质感=强 / 画面纯净度=中。

### 22. 新艺术运动
- **英文名**：Art Nouveau（穆夏 Mucha 风格，公认叫法）
- **定义**：蔓藤曲线、装饰边框、平色块的世纪末装饰风。
- **英文风格尾巴**：`Art Nouveau poster style in the manner of Alphonse Mucha, sinuous organic vine lines framing the composition, flat decorative color fields with muted golds and dusty pinks, ornamental halo and arabesque borders, elegant elongated figures, lithographic print texture`
- **适合**：片头海报、香水/酒类广告叙事、神话女性主角。**不适合**：现代都市写实。
- **评审维度**：细节呈现=强（纹饰细节）/ 光影质感=弱（装饰性平光）/ 画面纯净度=强。

### 23. 构成主义海报
- **英文名**：Russian Constructivism
- **定义**：红黑几何、对角线构图、革命宣传画的平面设计传统。
- **英文风格尾巴**：`Russian Constructivist poster style, bold red black and cream flat geometry, dynamic diagonal composition, heavy grotesque sans-serif shapes used purely as graphic forms (no legible text), grainy lithographic ink texture, photomontage-cut edges`
- **适合**：政治寓言、运动题材片头、工业颂歌。**不适合**：柔和情感戏。（注意：模型生成文字必乱码——尾巴里显式声明「文字仅作图形、无可读文本」。）
- **评审维度**：细节呈现=弱 / 光影质感=弱 / 画面纯净度=强（平色块最抗崩坏的风格之一）。

### 24. 波普艺术
- **英文名**：Pop Art（利希滕斯坦 Lichtenstein 体系）
- **定义**：印刷网点、粗描边、高饱和的商业文化挪用画风。
- **英文风格尾巴**：`Pop Art style in the manner of Lichtenstein, Ben-Day dot shading at visible scale, bold uniform black outlines, flat primary red yellow and cyan, halftone print texture, comic-panel dramatization with exaggerated expressions, no realistic rendering`
- **适合**：都市爱情喜剧、消费主义讽刺、MV 段落。**不适合**：写实悲剧。
- **评审维度**：细节呈现=弱（网点化）/ 光影质感=弱 / 画面纯净度=强。

### 25. 浮世绘木版画
- **英文名**：Ukiyo-e Woodblock Print（歌川广重/葛饰北斋体系）
- **定义**：平面色块、勾线、云纹波纹程式的日本木版画传统。
- **英文风格尾巴**：`ukiyo-e woodblock print style, flat layered color planes with visible woodgrain impression texture, bold contour outlines, stylized wave and cloud motifs, indigo prussian blue with ochre and blush accents, elevated bird's-eye staging, no Western perspective shading`
- **适合**：旅途风景、海与山、四季物候、日式志怪。**不适合**：纵深追逐、写实面部特写。
- **评审维度**：细节呈现=中（程式化纹理强）/ 光影质感=弱（无光源阴影）/ 画面纯净度=强。

### 26. 水彩插画
- **英文名**：Watercolor Illustration
- **定义**：留白呼吸感、水痕边缘的现代绘本水彩。
- **英文风格尾巴**：`watercolor illustration, luminous transparent washes with granulating pigment edges, soft wet-on-wet bleeding, untouched paper-white highlights, delicate ink pen linework over loose washes, airy pastel palette, visible cold-press paper texture`
- **适合**：童话绘本、诗歌影像、宠物与日常。**不适合**：黑暗惊悚、金属机械重题材。
- **评审维度**：细节呈现=弱到中 / 光影质感=中（透光感佳但无强光影）/ 画面纯净度=强（留白天然「净化」画面）。

### 27. 木刻版画
- **英文名**：Woodcut / Linocut Engraving
- **定义**：刀刻线条+强烈黑白对比的版画传统（麦绥莱勒、旧德式木刻）。
- **英文风格尾巴**：`woodcut engraving style, gouge-carved bold black and white shapes, directional hatch lines modeling form, raw expressive edge quality, high-contrast no-gray tonality, rough handmade paper texture, expressionist woodcut tradition`
- **适合**：抗争叙事、寓言、历史苦难、片头章节数字。**不适合**：柔和温情、丰富色彩需求。
- **评审维度**：细节呈现=中（刀线即细节）/ 光影质感=中（纯黑白对比替代光影）/ 画面纯净度=强。

### 28. 中世纪现代插画
- **英文名**：Mid-Century Modern Illustration（1950s 美国插画风，公认叫法）
- **定义**：丝网质感、几何简化、 constrained palette 的战后广告插画。
- **英文风格尾巴**：`mid-century modern illustration, 1950s screen-print texture with slight ink misregistration, simplified geometric shapes, limited palette of mustard teal coral and cream, stylized long-limbed figures, flat editorial composition, subtle paper grain`
- **适合**：广告叙事、复古未来、家庭喜剧。**不适合**：写实恐怖。
- **评审维度**：细节呈现=弱 / 光影质感=弱 / 画面纯净度=强。

---

## 五、类型片与年代质感系（Genre & Period Texture）

基底多为写实电影感+已命名的类型/年代滤镜。

### 29. 赛博朋克
- **英文名**：Cyberpunk（《银翼杀手》《神经漫游者》谱系，用户点名）
- **定义**：高科技低生活——霓虹雨夜、东亚招牌、义体与全息的城市反乌托邦。
- **英文风格尾巴**：`cyberpunk metropolis, rain-soaked neon streets with multilingual glowing signage as background dressing (no legible text), cyan-magenta against sodium amber palette, volumetric haze and steam vents, wet reflective surfaces, holographic light flicker, high-tech grime, anamorphic night lensing`
- **适合**：AI/义体/底层反叛叙事、都市悬疑。**不适合**：田园田园诗、历史正剧。
- **评审维度**：细节呈现=强（雨夜反射吃细节）/ 光影质感=极强 / 画面纯净度=中（霓虹伪色与暗部噪声需盯防，文字招牌必须禁可读）。

### 30. 蒸汽朋克
- **英文名**：Steampunk
- **定义**：维多利亚时代+黄铜齿轮蒸汽机械的复古未来主义。
- **英文风格尾巴**：`steampunk world, Victorian brass and copper machinery with visible rivets gears and pressure gauges, billowing steam, sepia-warm industrial palette with patinated verdigris accents, gaslight and forge-glow lighting, worn leather and riveted iron textures`
- **适合**：发明家叙事、冒险探险、机械奇观。**不适合**：极简现代、清冷科幻。
- **评审维度**：细节呈现=极强（机械细节即看点）/ 光影质感=强 / 画面纯净度=中（零件复杂度高，跨镜机械一致性需正典逐件锁死）。

### 31. 柴油朋克
- **英文名**：Dieselpunk（战间期美学，公认叫法）
- **定义**：1920–40 年代柴油机械、装饰艺术与战争钢铁美学。
- **英文风格尾巴**：`dieselpunk aesthetic, interwar art-deco industrial design, riveted steel and matte olive-drab machinery, soot-stained surfaces and oil sheen, hard factory lighting with smoke haze, muted gunmetal ochre and rust palette, massive brutalist scale`
- **适合**：战争机械、独裁年代寓言、巨型载具。**不适合**：清新治愈系。
- **评审维度**：细节呈现=强 / 光影质感=强（烟霾硬光）/ 画面纯净度=中。

### 32. 原子朋克复古未来
- **英文名**：Atompunk / Retro-Futurism（《辐射》谱系，公认叫法）
- **定义**：1950 年代原子乐观主义+冷战塑料镀铬的未来想象。
- **英文风格尾巴**：`atompunk retro-futurism, 1950s atomic-age optimism, chrome fins bakelite plastics and cathode-ray glow, googie architecture curves, cheerful teal cream and cherry-red palette with rust undertones, technicolor-bright even lighting, Googie signage as graphic shapes only`
- **适合**：末日后的黑色幽默、太空竞赛怀旧。**不适合**：严肃硬科幻。
- **评审维度**：细节呈现=中 / 光影质感=中（平亮 technicolor 光）/ 画面纯净度=强。

### 33. 太阳朋克
- **英文名**：Solarpunk
- **定义**：可再生能源+垂直绿化的乐观生态未来主义。
- **英文风格尾巴**：`solarpunk future, art-nouveau-inflected green architecture with vertical gardens and photovoltaic glass, golden-hour sunlight through lush foliage, warm clean palette of jade cream and terracotta, dew-fresh plant detail, optimistic airy atmosphere, soft volumetric sun shafts`
- **适合**：生态寓言、治愈系未来、儿童向环保叙事。**不适合**：黑色压抑题材。
- **评审维度**：细节呈现=强（植被细节）/ 光影质感=强 / 画面纯净度=强。

### 34. 意式西部片
- **英文名**：Spaghetti Western（莱昂内 Sergio Leone 谱系，公认叫法）
- **定义**：1960 年代欧洲拍摄的西部片——极广角脸特写、灼黄荒漠、漂白高光。
- **英文风格尾巴**：`spaghetti western style, sun-bleached high-contrast widescreen, dust haze and heat shimmer over badlands, extreme close-ups against brutal wide landscapes, squinting eye detail, cracked earth and sweat-glistened skin textures, sepia ochre palette with blown highlights, Morricone-esque standoff framing`
- **适合**：复仇、赏金、荒漠对峙。**不适合**：都市、海洋、冬季题材。
- **评审维度**：细节呈现=强（面部纹理特写）/ 光影质感=强（漂白强光）/ 画面纯净度=中（尘暴易被模型放大成脏斑，需常量块定义）。

### 35. 铅黄电影
- **英文名**：Giallo（意大利铅黄惊悚传统，公认叫法）
- **定义**：高饱和原色打光的风格化惊悚悬疑片。
- **英文风格尾巴**：`giallo thriller aesthetic, saturated primary-color gel lighting in deep reds and electric blues, sharp stylized shadows, glossy surfaces and black gloves detail, 1970s Italian cinema grain and slight anamorphic softness, heightened artificial mise-en-scène`
- **适合**：悬疑连环案、心理惊悚、复古 MV。**不适合**：儿童、写实纪实。
- **评审维度**：细节呈现=中 / 光影质感=强（彩色凝胶光是记忆点）/ 画面纯净度=中。

### 36. 八十年代合成波/VHS
- **英文名**：1980s Synthwave / VHS Analog
- **定义**：霓虹网格日落+家用录像带磁带噪点的年代滤镜。
- **英文风格尾巴**：`1980s synthwave VHS aesthetic, sunset gradient of magenta cyan and chrome, retro grid horizon used sparingly, scanlines tape noise and chromatic bleeding at frame edges, slight tracking wobble, glowy neon rim light, analog softness throughout, no burned-in text or timecode`
- **适合**：怀旧冒险、赛车夜驰、复古游戏题材。**不适合**：前数码年代的历史剧。
- **评审维度**：细节呈现=弱（磁带模糊）/ 光影质感=强（霓虹辉光）/ 画面纯净度=弱（噪点是风格本体，须显式禁烧入文字）。

### 37. Super 8 家庭录像
- **英文名**：Super 8 Home Movie
- **定义**：八毫米胶片家庭影像——曝光不稳、边缘烧蚀、阳光过曝。
- **英文风格尾巴**：`Super 8 home movie footage, warm faded Kodachrome-like tones, heavy gate weave and dust scratches, overexposed sunlit highlights, soft vintage lens vignette, candid handheld framing, nostalgic 1970s summer palette, audible-silence visual rhythm, no titles`
- **适合**：回忆叙事、亲情题材、「旧录像带里的真相」。**不适合**：奇观动作。
- **评审维度**：细节呈现=弱 / 光影质感=中（过曝即情绪）/ 画面纯净度=弱（划痕尘埃为风格）。

### 38. 柯达克罗姆 1970s
- **英文名**：Kodachrome 1970s
- **定义**：柯达克罗姆反转片的暖红褐调与细腻颗粒，70 年代新好莱坞底色。
- **英文风格尾巴**：`1970s Kodachrome film look, warm red-brown shifted palette with muted greens, fine-grain reversal film texture, soft natural daylight with gentle halation on highlights, period-accurate wardrobe fabrics in corduroy and polyester sheen, unhurried wide framing`
- **适合**：年代剧、公路片、真相调查叙事。**不适合**：未来/科幻。
- **评审维度**：细节呈现=强 / 光影质感=强 / 画面纯净度=强（细颗粒风格内自洽）。

---

## 六、东方美学系（Eastern Aesthetics）

### 39. 中国传统水墨泼墨 ⭐实测（中国传统水墨泼墨样张通过）
- **英文名**：Chinese Ink-Wash Splash-Ink（xieyi 泼墨大写意）
- **定义**：墨分五色、泼洒笔意、留白即构图的写意水墨传统。
- **英文风格尾巴**：`traditional Chinese ink-wash painting, splashed-ink xieyi brushwork, ink in five tones from burnt-black to pale grey wash, generous unpainted white space as composition, rice-paper absorbent texture, occasional single vermilion seal-red accent, mist and void depth, no hard outlines, no Western shading`
- **适合**：山水、侠隐、禅意、诗词影像。**不适合**：需要精确道具连续性的叙事（墨形不稳定，道具时间线会漂）。
- **评审维度**：细节呈现=弱到中（写意吞细节）/ 光影质感=弱（无光源体系）/ 画面纯净度=强（留白净化），但泼墨随机性需防「每镜墨形漂移」。

### 40. 2.5D 工笔重彩神话动画 ⭐实测（国产神话动画2.5D工笔重彩样张通过）
- **英文名**：2.5D Gongbi Heavy-Color Mythic Animation
- **定义**：工笔线描+重彩矿物色的国产神话动画路线（2.5D 层深）。
- **英文风格尾巴**：`2.5D Chinese mythic animation, gongbi fine line-drawing outlines with heavy mineral pigment colors, azurite blue malachite green cinnabar red and gold leaf accents, layered dioramic depth with painted backdrop planes, ornate cloud-and-wave pattern fills, rich textile and gold-thread embroidery detail, temple mural glow lighting`
- **适合**：封神/西游系神话、庙宇奇观、瑞兽题材。**不适合**：现代都市写实。
- **评审维度**：细节呈现=极强（纹样与织金）/ 光影质感=中（壁画式光，非物理光）/ 画面纯净度=中（金线密绘处易糊，需盯防）。

### 41. 敦煌壁画风
- **英文名**：Dunhuang Mural Style
- **定义**：莫高窟壁画——飞天线描、土红底、斑驳矿物褪色。
- **英文风格尾巴**：`Dunhuang mural style, Tang-dynasty Buddhist cave painting aesthetic, ochre earth-red ground with lapis azurite and malachite pigments faded by age, flowing ribboned apsara lines, flaking plaster texture with exposed under-layer, flat sacred frontal composition, candlelit grotto warmth`
- **适合**：丝路叙事、乐舞飞天、宗教美术短片。**不适合**：动态追逃戏。
- **评审维度**：细节呈现=强（壁画线描）/ 光影质感=中（烛光暖调可用）/ 画面纯净度=中（「斑驳」指令可能被模型放大成脏画面，需量化剥落程度）。

### 42. 中国经典赛璐璐动画
- **英文名**：Classic Chinese Cel Animation（上美影上海美术电影制片厂体系，公认叫法）
- **定义**：《大闹天宫》时代的国产手绘动画——京剧脸谱化造型与装饰性背景。
- **英文风格尾巴**：`classic Shanghai Animation Film Studio cel animation, ink-and-gouache hand-painted cels, Peking-opera-inspired costume and face patterns, ornate decorative backgrounds in temple frieze style, vivid flat pigment palette, theatrical staging with graceful elongated motion`
- **适合**：神话、戏曲题材、民族乐舞。**不适合**：写实、科幻。
- **评审维度**：细节呈现=强（装饰纹样）/ 光影质感=弱到中 / 画面纯净度=强。

### 43. 皮影剪纸风
- **英文名**：Chinese Shadow Puppetry & Paper-cut（皮影/剪纸，公认非遗传统）
- **定义**：镂空牛皮影偶+窗花剪纸的平面光影戏。
- **英文风格尾巴**：`Chinese shadow puppetry style, translucent oxblood hide puppets with intricate pierced cut-out patterns and jointed limbs, warm backlit screen glow, red paper-cut window flower framing motifs, flat lateral staging, carved-line detail only, folk pigment accents`
- **适合**：民间传说、年节题材、成语故事。**不适合**：写实对话戏、3D 空间动作。
- **评审维度**：细节呈现=中（镂空纹样即细节）/ 光影质感=强（背光幕布是体系本体）/ 画面纯净度=强。

### 44. 竹林武侠电影
- **英文名**：Wuxia Cinema（胡金铨《侠女》/《卧虎藏龙》竹林谱系，公认叫法）
- **定义**：写意武侠片——竹海青绿、衣袂飘逸、写意留白的实拍武侠美学。
- **英文风格尾巴**：`wuxia cinema aesthetic, emerald bamboo sea with drifting mist, weightless wire-work grace with flowing silk robes caught mid-air, jade-green and ivory palette, soft overcast canopy light with shafts through leaves, ink-painting-influenced composition and negative space`
- **适合**：侠义恩仇、轻功奇观、山林隐逸。**不适合**：都市、科幻。
- **评审维度**：细节呈现=中 / 光影质感=强（竹林透光）/ 画面纯净度=强。

### 45. 侘寂物哀
- **英文名**：Wabi-Sabi / Mono no aware
- **定义**：不完美、无常与静寂的日式美学（非画面风格，而是贯穿构图与光线的气质）。
- **英文风格尾巴**：`wabi-sabi aesthetic, quiet asymmetrical composition with generous emptiness, weathered cedar paper and hand-thrown ceramic textures, muted greige palette with single seasonal accent, soft north-window diffused light, falling petal or drifting dust motes, melancholic stillness`
- **适合**：物哀小品、匠人、告别与季节叙事。**不适合**：快节奏动作、高饱和喜剧。
- **评审维度**：细节呈现=强（材质包浆细节）/ 光影质感=强（柔化漫射）/ 画面纯净度=极强。

### 46. 韩式条漫风
- **英文名**：Korean Webtoon Style
- **定义**：竖屏条漫的数字绘画——干净厚涂、柔光渐变、剧集化分镜。
- **英文风格尾巴**：`Korean webtoon digital painting style, clean soft-shaded rendering with airbrushed gradients, polished idol-drama character faces, muted contemporary palette, vertical-scroll panel flow adapted to widescreen, subtle glow overlays, crisp digital sharpness`
- **适合**：都市恋爱、校园、职场 drama。**不适合**：粗粝写实、乡土年代戏。
- **评审维度**：细节呈现=中 / 光影质感=中（柔光为主）/ 画面纯净度=极强（纯数字输出最干净的一类）。

### 47. 新中式插画
- **英文名**：Neo-Chinese Illustration（「新中式」国风插画，国内插画圈公认叫法）
- **定义**：传统元素+现代扁平厚涂的国风数字插画。
- **英文风格尾巴**：`neo-Chinese style digital illustration, contemporary flat-painted rendering with traditional motifs, jade celadon and vermilion palette with gold accents, flowing cloud-and-water ripples as graphic patterns, delicate hanfu fabric detail, soft ambient glow, elegant negative space`
- **适合**：国风广告、节日题材、文物活化叙事。**不适合**：历史考据正剧（易混朝代元素，需正典锁死）。
- **评审维度**：细节呈现=中到强 / 光影质感=中 / 画面纯净度=强。

---

## 七、实验与混合媒介系（Experimental & Hybrid Media）

### 48. 逐格转描
- **英文名**：Rotoscope（《黑暗扫描仪》《梦想唤醒生活》谱系，公认叫法）
- **定义**：实拍逐帧手绘覆盖——真人运动+绘画表皮。
- **英文风格尾巴**：`rotoscope animation in the A Scanner Darkly manner, live-action motion traced with wobbling hand-drawn line work, shifting painterly color patches that subtly morph frame to frame, dreamlike identity uncertainty, flat graphic backgrounds, 24fps drawn texture`
- **适合**：身份悬疑、梦核、药物/记忆题材。**不适合**：硬科幻、精确道具叙事（线条游移会破坏道具一致性）。
- **评审维度**：细节呈现=中 / 光影质感=中 / 画面纯净度=弱（游移线条是风格本体，QC 须区分）。Kling 提示：实拍基底+绘画覆盖两头都要锚定，否则取折中。

### 49. 黑色木偶超现实
- **英文名**：Dark Surreal Stop-motion（奎氏兄弟 Brothers Quay / 史文克梅耶 Švankmajer 谱系，公认叫法）
- **定义**：破旧玩偶、锈蚀物件的梦魇定格超现实。
- **英文风格尾巴**：`dark surrealist stop-motion in the Brothers Quay tradition, decaying bisque dolls and rusted escapement mechanisms, sepia monochrome gloom with single flickering bulb, cobweb and dust micro-texture, miniature room claustrophobia, jerky unsettling motion, dreamlike discontinuity`
- **适合**：心理恐怖、机械谵妄、成人童话暗面。**不适合**：合家欢、明快叙事。
- **评审维度**：细节呈现=强（锈蚀微细节）/ 光影质感=极强（单灯泡昏光）/ 画面纯净度=中（脏旧即风格，但需防模型越过定义的脏线）。

### 50. 像素艺术 8-bit
- **英文名**：Pixel Art / 8-bit
- **定义**：低分辨率像素块的复古电子游戏画面。
- **英文风格尾巴**：`pixel art in 16-bit console style, strictly aligned pixel grid with dithered shading, limited 32-color palette, crisp hard pixel edges with no anti-aliasing, side-scrolling game staging, CRT phosphor glow at frame edges, chiptune-era visual rhythm`
- **适合**：游戏改编、怀旧喜剧、规则怪谈。**不适合**：写实情感特写。
- **评审维度**：细节呈现=弱（像素即抽象）/ 光影质感=弱（dither 模拟）/ 画面纯净度=强（但模型极易破像素网格混入平滑渲染，需在常量块写死「无抗锯齿、禁平滑渐变」）。

### 51. 低多边形复古 3D
- **英文名**：PS1-Era Low-Poly 3D（公认叫法）
- **定义**：初代 PlayStation 的低面数模型+仿射贴图扭曲怀旧感。
- **英文风格尾巴**：`retro PS1-style low-poly 3D, chunky low vertex-count models, affine texture warping and wobbly vertices, dithered per-vertex lighting, grainy CRT display with scanline softness, fog-shrouded draw distance, muted 1990s game palette`
- **适合**：恐怖游戏改编（P.T. 式走廊）、复古怀旧、meta 叙事。**不适合**：美术细节展示型题材。
- **评审维度**：细节呈现=弱 / 光影质感=弱（顶点光照生硬）/ 画面纯净度=中（「低劣」需量化到风格线内）。

### 52. 故障艺术/数据损坏
- **英文名**：Glitch Art / Datamosh
- **定义**：数字信号损坏作为美学——色道错位、像素撕裂、压缩伪影。
- **英文风格尾巴**：`glitch art aesthetic, RGB channel displacement and datamosh pixel smearing, scanline tearing and compression block artifacts as intentional style, corrupted-signal palette shifts, intermittent visual stability windows for narrative readability, digital decay, no readable text`
- **适合**：AI 觉醒题材、监控惊悚、赛博身份危机。**不适合**：线性温情叙事（只在特定段落用）。
- **评审维度**：细节呈现=弱 / 光影质感=弱 / 画面纯净度=弱（损坏即风格；必须留「可读窗口」否则叙事崩）。建议仅作段落级风格，不作全片基底。

### 53. 混合媒介拼贴
- **英文名**：Mixed-Media Collage
- **定义**：剪纸、旧报纸、照片碎片、缝线的实物拼贴画面。
- **英文风格尾巴**：`mixed-media collage animation, torn-paper edges magazine cut-outs and fabric scraps layered with visible depth, visible stitching tape and pin fasteners, coffee-stained newsprint texture, handcrafted diorama lighting with soft real shadows, tactile analog warmth`
- **适合**：诗歌影像、家庭记忆、环保寓言。**不适合**：连贯动作叙事。
- **评审维度**：细节呈现=强（实物肌理）/ 光影质感=强（实物布光）/ 画面纯净度=中（层间阴影需防糊）。

---

## 八、待办（Todo）

> **状态（2026-12-27 晚拍板）**：A 节「预生成铺墙」方案（294 / 98 灵感值补齐 53 条）**已取消**。现行策略 = **随用随长**（见 `docs/history/interaction-design.md` v7 §5）：初始推荐池只含 6 条已实测风格（写实电影感 / 皮克斯式 3D / 水墨泼墨 / 2.5D 工笔重彩 / 水墨动画 / 黑金水墨），屏1 由 agent 按关键词推理 Top-3~4 动态子集点选；自定义风格样张确认后自动入库（origin=custom）；无样张风格不进推荐池。A 节以下保留为历史方案，不再执行。

### A. 基准样张生成（未实测风格逐条验证）

- **单价依据**：项目实测 2k 生图 2 灵感值/张（pipeline.zh-CN.md 单价基准）。
- **候选张数**：按定妆帧纪律，每风格先出 **3 张候选**（低/中/高信息量各一张），亲读裁决后再决定是否进入样片实测。每风格成本 3×2=**6 灵感值**。
- **总量**：53 条风格 × 6 = **318 灵感值**（全量验证）；已实测 4 条（#1/#11/#39/#40）可跳过，实付 49×6=**294 灵感值**。
- **最小可行版**：预算紧张时每风格 1 张（2 灵感值）→ 49×2=**98 灵感值**，通过者再补 2 张。
- **样张内容规范**：每张样张必须含同一「标准测试场景」prompt（固定 1 人物+1 标志物+三层景深+固定光源方向），只替换风格尾巴——保证风格间可比；同时记录该风格三维度自评分。
- **执行顺序建议**：东方美学系（与已实测两条同源，迁移风险低）→ 动画系 → 写实电影系 → 类型片系 → 实验系（实验系风险最高，且 #52 建议只作段落风格）。
- **验收标准**：样张三维度自评 ≥2/5 且无明显崩坏 → 进入候选池；两次重投仍崩 → 该风格标记「Kling 不适用」，移入附录。

### B. 自定义风格入口（设计占位）

- **入口形态**：在美术正典阶段（Stage 3）新增「风格选型」子步骤：agent 展示本库分类学 → 用户点名或组合（基底×Period×Genre×Lighting）→ agent 拼装风格尾巴 → 生成 3 张基准样张（同 A 节成本与验收）→ 用户裁决后写入常量块 A0「渲染风格」字段。
- **数据结构占位**：每条风格在库中即一条记录 `{id, zh_name, en_name, tail, strengths[3], tested, sample_refs[]}`，样张验证后回填 `tested=true` 与 `sample_refs`；自定义风格走同一结构，`origin=custom`，避免工具链双轨。
- **组合变体登记**：用户组合出的变体先登记为「X×Y 变体」附注，不新增 id；样张实测通过且复用 ≥2 次后再升格独立条目。
- **禁止项**：自定义名称若在影视史/美术史中无出处，必须以描述性命名（如「底片扫描颗粒+青橙分级」）而非生造风格名。

---

*来源与体例：所有风格名均有影视史/美术史出处或社区公认叫法（film noir、ligne claire、ukiyo-e、giallo、wabi-sabi、Arcane-style painterly 3D 等）；⭐ 四条为本仓样张实测。本文件为初稿，样张验证后更新各条三维度评级。*
