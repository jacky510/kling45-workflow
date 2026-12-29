# fonts/ — 片名叠加用字体

`title_overlay.py` 叠字用的书法/正文字体，均为 **SIL Open Font License 1.1**（OFL）开源许可，可免费商用（OFL 要求：不得单独出售字体文件本体、改名再分发需遵守保留许可声明等条款，详见各上游 LICENSE）。

| 字体 | 角色 | 来源与许可出处 |
|---|---|---|
| `MaShanZheng-Regular.ttf` | 首选（毛笔楷书，片名效果最佳） | Google Fonts「Ma Shan Zheng」：<https://fonts.google.com/specimen/Ma+Shan+Zheng>，OFL 1.1 |
| `LXGWWenKai-Medium.ttf` | 备选（霞鹜文楷，风格偏文气） | GitHub lxgw/LxgwWenKai：<https://github.com/lxgw/LxgwWenKai>，OFL 1.1 |

用法：

```bash
python tools/title_overlay.py video.mp4 --chars 真假美猴王 \
    --font fonts/MaShanZheng-Regular.ttf --out out.mp4
```
