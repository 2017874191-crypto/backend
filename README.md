# 小语种学习后端（Flask）

后端提供上传和解析多种材料的接口，返回结构化的学习资料数据。

## 启动

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

python wsgi.py
```

## 主要接口

- `POST /api/upload-text`  
  - 输入：文件（txt/md/csv/pdf/jpg/jpeg/png）、纯文本或网页 URL  
  - 可选参数：`target_language`、`level`、`purpose`  
  - 输出：包含概要、大纲、要点以及段落/句子/词级结构的 JSON，供前端渲染学习页面使用。

