# 履历工坊 · Résumé Workbench

本机运行的中英文简历编辑器。上传简历和岗位描述后，可以查看匹配诊断、补充经历、审核改写，并在可视化编辑器里选模板、拖动栏目和条目。预览和下载采用同一份 Typst PDF。

## 开始使用

需要 Python 3.10 或更新版本。中国大陆常用的简体中文字体可选 Noto Sans CJK SC。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py --enable-codex
```

打开 [本机工作台](http://127.0.0.1:8765/)。Windows PowerShell 使用 `.venv\Scripts\Activate.ps1` 激活环境。

Codex 模式使用已在本机登录的 Codex CLI，可搜索公开岗位资料和参考文章。也可以选择自带模型 API，填写 OpenAI 兼容的 Chat Completions 地址、模型名和密钥，或选择手动导入。用 `examples/` 中的虚构简历、岗位描述和分析 JSON 可以体验手动流程。

## 模板参考

工作台使用适配中文、肖像和网页编辑的 Typst 模板。版式参考 [Modern CV](https://github.com/ptsouchlos/modern-cv)、[Brilliant CV](https://github.com/yunanwg/brilliant-CV)、[Basic Resume](https://github.com/stuxf/basic-typst-resume-template)、[Neat CV](https://github.com/dialvarezs/neat-cv) 和 [Atlas](https://github.com/davidculemann/typst-templates)。

## 测试

```sh
python -m unittest discover -s tests -v
```

## 隐私

服务仅监听本机，上传文件和模型密钥不会写入工作进度。使用模型时，相关文本会发送到所选服务。保存的工作进度含原简历、草稿及你上传的肖像，请保存在本机。

项目代码采用 [MIT 许可证](LICENSE)。
