# AI 小语种学习资料后端（Flask）

本后端提供文本文件上传与解析接口，用于生成学习资料（提纲、知识点、问答等）。

## 快速开始

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

set FLASK_APP=wsgi.py
set FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000
```

默认提供接口：

- `POST /api/upload-text`：上传文本文件（目前示例支持 .txt），返回生成的学习资料结构。

实际项目中，你可以在 `app/services/study_generator.py` 中接入自己的大模型或第三方 AI 服务。
