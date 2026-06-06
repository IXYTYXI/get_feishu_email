# BOSS简历邮件自动入库工作流状态定义
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from utils.file.file import File


class GlobalState(BaseModel):
    """全局状态定义"""
    # 用户信息
    user_id: str = Field(default="", description="触发工作流的飞书用户ID")
    creator_name: str = Field(default="", description="创建人姓名(动态获取)")
    
    # 邮件相关信息
    message_id: str = Field(default="", description="邮件消息ID")
    sender_email: str = Field(default="", description="发件人邮箱")
    sender_name: str = Field(default="", description="发件人名称")
    email_subject: str = Field(default="", description="邮件主题")
    email_content: str = Field(default="", description="邮件正文")
    attachments: List[File] = Field(default=[], description="邮件附件列表")
    attachment_ids: List[str] = Field(default=[], description="飞书附件ID列表")
    attachment_names: List[str] = Field(default=[], description="附件文件名列表")
    
    # 处理状态
    is_boss_email: bool = Field(default=False, description="是否为BOSS直聘邮件")
    timestamp_text: str = Field(default="", description="东八区北京时间文本(精确到毫秒)")
    
    # 多维表格相关
    table_url: str = Field(default="", description="多维表格URL")
    record_id: str = Field(default="", description="创建的记录ID")
    attachment_key: str = Field(default="", description="附件在对象存储中的key")
    attachment_url: str = Field(default="", description="附件访问URL")
    attachment_name: str = Field(default="简历.pdf", description="附件文件名")
    
    # 通知相关
    notification_sent: bool = Field(default=False, description="是否已发送通知")
    
    # 错误处理
    success: bool = Field(default=True, description="流程是否成功")
    error_message: str = Field(default="", description="错误信息")
    processing_stage: str = Field(default="", description="当前处理阶段")


class GraphInput(BaseModel):
    """工作流的输入 - 需要邮件ID和触发用户ID"""
    message_id: str = Field(..., description="飞书邮箱收到的邮件消息ID")
    user_id: str = Field(..., description="触发工作流的飞书用户ID（用于动态获取创建人姓名）")
    open_id: str = Field(default="", description="触发工作流的飞书用户open_id（用于发送私信）")


class GraphOutput(BaseModel):
    """工作流的输出"""
    success: bool = Field(default=False, description="是否成功入库")
    timestamp_text: str = Field(default="", description="入库时间戳文本")
    record_id: str = Field(default="", description="创建的记录ID")
    error_message: str = Field(default="", description="错误信息")


# 节点输入输出定义

class EmailParseInput(BaseModel):
    """邮件解析节点的输入"""
    message_id: str = Field(..., description="邮件消息ID")


class EmailParseOutput(BaseModel):
    """邮件解析节点的输出"""
    sender_email: str = Field(..., description="发件人邮箱")
    sender_name: str = Field(default="", description="发件人名称")
    email_subject: str = Field(default="", description="邮件主题")
    email_content: str = Field(default="", description="邮件正文")
    attachments: List[File] = Field(default=[], description="邮件附件列表")
    attachment_ids: List[str] = Field(default=[], description="飞书附件ID列表")
    attachment_names: List[str] = Field(default=[], description="附件文件名列表")


class BossEmailCheckInput(BaseModel):
    """BOSS邮件判断节点的输入"""
    sender_email: str = Field(..., description="发件人邮箱")


class BossEmailCheckOutput(BaseModel):
    """BOSS邮件判断节点的输出"""
    is_boss_email: bool = Field(..., description="是否为BOSS直聘邮件")


class UserInfoInput(BaseModel):
    """用户信息获取节点的输入"""
    user_id: str = Field(..., description="触发工作流的飞书用户ID")
    open_id: str = Field(default="", description="触发工作流的飞书用户open_id")


class UserInfoOutput(BaseModel):
    """用户信息获取节点的输出"""
    creator_name: str = Field(..., description="创建人姓名（从飞书用户信息获取）")
    user_id: str = Field(..., description="用户ID")
    open_id: str = Field(default="", description="用户的open_id")


class TimestampGenerateInput(BaseModel):
    """时间戳生成节点的输入"""
    # 无需输入参数,直接生成当前时间


class TimestampGenerateOutput(BaseModel):
    """时间戳生成节点的输出"""
    timestamp_text: str = Field(..., description="东八区北京时间文本")


class RecordCreateInput(BaseModel):
    """记录创建节点的输入 - 需要时间戳和创建人姓名"""
    timestamp_text: str = Field(..., description="时间戳文本")
    creator_name: str = Field(..., description="创建人姓名（动态获取）")


class RecordCreateOutput(BaseModel):
    """记录创建节点的输出"""
    record_id: str = Field(..., description="创建的记录ID")


class AttachmentDownloadInput(BaseModel):
    """附件下载节点的输入"""
    attachments: List[File] = Field(default=[], description="邮件附件列表")
    record_id: str = Field(..., description="记录ID")
    message_id: str = Field(default="", description="邮件消息ID（用于飞书附件下载API）")
    attachment_ids: List[str] = Field(default=[], description="飞书附件ID列表")
    attachment_names: List[str] = Field(default=[], description="附件文件名列表")


class AttachmentDownloadOutput(BaseModel):
    """附件下载节点的输出"""
    attachment_key: str = Field(..., description="附件在对象存储中的key")
    attachment_url: str = Field(default="", description="附件访问URL")
    attachment_name: str = Field(default="简历.pdf", description="附件文件名")


class AttachmentUpdateInput(BaseModel):
    """附件更新节点的输入 - 表格URL从配置文件读取"""
    record_id: str = Field(..., description="记录ID")
    attachment_key: str = Field(..., description="附件key")


class AttachmentUpdateOutput(BaseModel):
    """附件更新节点的输出"""
    updated: bool = Field(..., description="是否更新成功")
    success: bool = Field(default=True, description="整体流程是否成功")


class NotificationInput(BaseModel):
    """通知节点的输入"""
    open_id: str = Field(..., description="触发工作流的用户open_id（用于发送私信）")
    creator_name: str = Field(..., description="创建人姓名")
    timestamp_text: str = Field(..., description="时间戳文本")
    attachment_name: str = Field(default="简历.pdf", description="附件文件名")
    success: bool = Field(default=True, description="是否成功")


class BotMessageInput(BaseModel):
    """机器人消息处理节点的输入"""
    message_type: str = Field(..., description="消息类型：text/card")
    message_content: str = Field(..., description="消息内容")
    user_id: str = Field(..., description="发送消息的用户ID")
    open_id: str = Field(default="", description="用户的open_id")


class BotMessageOutput(BaseModel):
    """机器人消息处理节点的输出"""
    reply_message: str = Field(..., description="回复给用户的消息")
    action_taken: str = Field(default="", description="执行的动作")
    success: bool = Field(default=True, description="是否处理成功")


class NotificationOutput(BaseModel):
    """通知节点的输出"""
    notification_sent: bool = Field(..., description="是否已发送通知")


class TimeCalibrationInput(BaseModel):
    """时间校准节点的输入"""
    # 无需输入参数


class TimeCalibrationOutput(BaseModel):
    """时间校准节点的输出"""
    calibration_time: str = Field(..., description="校准时间")
    timezone: str = Field(default="Asia/Shanghai", description="时区")


class ShouldProcessResumeInput(BaseModel):
    """条件分支: 是否处理简历的输入"""
    is_boss_email: bool = Field(..., description="是否为BOSS直聘邮件")