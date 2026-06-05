# 飞书SDK API调用示例参考

## 邮箱API调用

```python
from lark_oapi.api.mail.v1 import (
    GetMailRequest,
    GetMailResponse,
    GetMailResponseBody
)

# 获取邮件详情
request = GetMailRequest.builder() \
    .user_id_type("open_id") \
    .path_message_id(message_id) \
    .build()

response = client.mail.v1.mail.get(request)

if response.success():
    mail: GetMailResponseBody = response.data
    # 处理邮件数据
```

## 多维表格API调用

```python
from lark_oapi.api.bitable.v1 import (
    CreateAppTableRecordRequest,
    CreateAppTableRecordResponseBody,
    CreateAppTableRecordRequestBody
)

# 创建记录
request = CreateAppTableRecordRequest.builder() \
    .app_token(app_token) \
    .table_id(table_id) \
    .user_id_type("open_id") \
    .request_body(
        CreateAppTableRecordRequestBody.builder()
            .app_table_record({
                "fields": {
                    "时间戳文本": timestamp_text,
                    "创建人": creator_name
                }
            })
            .build()
    ) \
    .build()

response = client.bitable.v1.app_table_record.create(request)

if response.success():
    data: CreateAppTableRecordResponseBody = response.data
    record_id = data.app_table_record.record_id
```

## 私信API调用

```python
from lark_oapi.api.im.v1 import (
    CreateMessageRequest,
    CreateMessageResponseBody,
    CreateMessageRequestBody
)

# 发送私信
request = CreateMessageRequest.builder() \
    .receive_id_type("open_id") \
    .request_body(
        CreateMessageRequestBody.builder()
            .receive_id(user_open_id)
            .msg_type("text")
            .content(json.dumps({"text": message_content}))
            .build()
    ) \
    .build()

response = client.im.v1.message.create(request)

if response.success():
    # 发送成功
```

## 注意事项

1. 飞书SDK的API调用需要使用 `.builder()` 模式
2. Response需要检查 `.success()` 状态
3. ResponseBody通过 `response.data` 获取
4. 不同API的path参数不同，需要参考官方文档