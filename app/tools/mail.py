"""
邮件 MCP 工具
提供邮件列表查看、邮件详情查看、邮件发送三个 MCP 工具
"""
from typing import Optional

from app.core.context import require_user_id
from app.core.logging import get_logger
from app.mcp_server.app import mcp_tool
from app.services import imap_service, smtp_service
from app.services.user_store import user_store

logger = get_logger()


@mcp_tool(
    name="get_mail_list",
    description="获取邮箱中的邮件列表。返回邮件摘要（主题、发件人、日期等），支持分页和按主题搜索。",
)
async def get_mail_list(
    email: str,
    folder: str = "INBOX",
    limit: int = 20,
    offset: int = 0,
    query: Optional[str] = None,
) -> dict:
    """获取邮箱中的邮件列表。

    Args:
        email: 邮箱地址（必须已通过 /api/v1/register 注册）
        folder: 邮箱文件夹，默认 INBOX
        limit: 每页数量，默认 20
        offset: 偏移量，默认 0
        query: 按主题搜索关键词
    """
    user_id = require_user_id()
    account = user_store.validate_access(user_id, email)
    mails = await imap_service.fetch_mail_list(
        email=account.email,
        passkey=account.passkey,
        folder=folder,
        limit=limit,
        offset=offset,
        query=query,
    )
    return {"total": len(mails), "offset": offset, "mails": mails}


@mcp_tool(
    name="get_mail_detail",
    description="获取指定邮件的详细内容，包括完整正文（纯文本和 HTML）、收件人、抄送人和附件列表。",
)
async def get_mail_detail(
    email: str,
    mail_uid: str,
    folder: str = "INBOX",
) -> dict:
    """获取指定邮件的详细内容。

    Args:
        email: 邮箱地址（必须已通过 /api/v1/register 注册）
        mail_uid: 邮件 UID（从 get_mail_list 返回结果中获取）
        folder: 邮箱文件夹，默认 INBOX
    """
    user_id = require_user_id()
    account = user_store.validate_access(user_id, email)
    detail = await imap_service.fetch_mail_detail(
        email=account.email,
        passkey=account.passkey,
        mail_uid=mail_uid,
        folder=folder,
    )
    if detail is None:
        return {"error": f"未找到 UID 为 {mail_uid} 的邮件"}
    return detail


@mcp_tool(
    name="send_email",
    description="发送邮件，支持纯文本和 HTML 格式。自动检测正文是否含 HTML 标签。",
)
async def send_mail(
    from_email: str,
    to_email: str,
    subject: str,
    body: str,
) -> dict:
    """发送邮件。

    Args:
        from_email: 发件人邮箱（必须已通过 /api/v1/register 注册）
        to_email: 收件人邮箱
        subject: 邮件主题
        body: 邮件正文，支持纯文本或 HTML
    """
    user_id = require_user_id()
    account = user_store.validate_access(user_id, from_email)
    return await smtp_service.send_email(
        from_email=account.email,
        passkey=account.passkey,
        to_email=to_email,
        subject=subject,
        body=body,
    )
