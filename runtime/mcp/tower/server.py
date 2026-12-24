#!/usr/bin/env python3
# 依赖统一声明在 runtime/pyproject.toml，版本由 uv.lock 钉死；
# 由 scripts/run-mcp.sh 通过 `uv run --project`（或 Windows 独立包内置 Python）拉起。
"""spec-tower 轻量 MCP 入口：直连读写 Tower 任务与评论，不写本地缓存、不依赖 Skill。

Mac App 与 Windows 独立压缩包共用本文件作为唯一入口源码；底层实现全部复用
`runtime/mcp/requirement/providers/tower/`。
"""
from __future__ import annotations

from pathlib import Path
import sys
from typing import Any

# Windows 控制台/stdio 默认可能是 GBK，在任何输出前强制 UTF-8 避免中文 JSON 乱码。
for _stream in (sys.stdin, sys.stdout, sys.stderr):
    reconfigure = getattr(_stream, "reconfigure", None)
    if callable(reconfigure):
        try:
            reconfigure(encoding="utf-8")
        except Exception:
            pass

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from requirement.providers import tower  # noqa: E402


mcp = FastMCP("SpecWeaver Tower")


@mcp.tool()
async def tower_check_auth(url: str = "") -> dict[str, str]:
    """检查 Tower 登录状态；传入任务链接时同时检查该任务的访问权限。"""
    return await tower.check_auth(url)


@mcp.tool()
async def tower_read_todo(url: str) -> dict[str, Any]:
    """直连读取 Tower 任务的标题、正文（Markdown）、评论、子任务与附件，不写本地缓存。"""
    return await tower.read_todo_inline(url)


@mcp.tool()
async def tower_list_member_todos(url: str) -> dict[str, Any]:
    """读取 Tower 成员任务清单（未完成 / 已完成 / 全部）的最小集列表，不读正文评论。"""
    return await tower.list_member_todos(url)


@mcp.tool()
async def tower_add_comment(
    url: str,
    content: str,
    dry_run: bool = True,
    files: list[str] | None = None,
) -> dict[str, Any]:
    """向 Tower 任务发布 Markdown 评论，可选附带本地 md/txt/xlsx/docx 文件。

    安全规则：必须先以 dry_run=True 获取预览（status='preview'）并经用户明确确认，
    再以 dry_run=False 真正发布，禁止跳过预览直接发布。
    """
    return await tower.add_comment(url, content, dry_run, files)


@mcp.tool()
async def tower_update_desc(
    url: str,
    content: str,
    mode: str = "append",
    dry_run: bool = True,
    images: list[str] | None = None,
) -> dict[str, Any]:
    """编辑 Tower 任务正文（Markdown），支持插入本地图片。

    参数说明：
    - mode: 'append'（默认，在原正文末尾追加，不丢失原图与原排版）或 'replace'（全量替换原正文）。
    - 插图方式：支持在 content 中直接写本地图片路径 `![说明](绝对路径)`，也可通过 images 传入本地图片绝对路径列表（追加到末尾）。支持 png/jpg/jpeg/gif/webp。
    - 安全规则：必须先以 dry_run=True 获取预览（status='preview'，不会提前上传图片）并经用户明确确认，
      再以 dry_run=False 真正提交；若 replace 预览返回原图减少警告，须提醒用户核对。
    """
    return await tower.update_desc(url, content, mode, dry_run, images)


@mcp.tool()
async def tower_read_document(url: str) -> dict[str, Any]:
    """直连读取 Tower 知识库文档的标题、正文（Markdown）与附件，不写本地缓存。"""
    return await tower.read_document(url)


@mcp.tool()
async def tower_update_document(
    url: str,
    content: str,
    mode: str = "append",
    dry_run: bool = True,
    images: list[str] | None = None,
) -> dict[str, Any]:
    """编辑 Tower 知识库文档正文（Markdown），支持插入本地图片，保留原标题与文档类型。

    参数说明：
    - mode: 'append'（默认，在原文档末尾追加）或 'replace'（全量替换原文档正文）。
    - 插图方式：支持在 content 中直接写本地图片路径 `![说明](绝对路径)`，也可通过 images 传入本地图片绝对路径列表（追加到末尾）。支持 png/jpg/jpeg/gif/webp。
    - 安全规则：必须先以 dry_run=True 获取预览（status='preview'，不会提前上传图片）并经用户明确确认，
      再以 dry_run=False 真正提交。
    """
    return await tower.update_document(url, content, mode, dry_run, images)


if __name__ == "__main__":
    mcp.run(transport="stdio")
