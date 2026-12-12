from __future__ import annotations

import os
from ipaddress import ip_address, ip_network
from typing import Any
from urllib.parse import urlsplit

STAGES = {
    "source_prepare": "Подготовка документа",
    "source_editor": "Редактура документа",
    "source_review": "Независимая проверка документа",
    "plan": "План курса",
    "author": "Уроки и вопросы к ним",
    "unit_review": "Проверка модуля",
    "content_review": "Сверка содержания курса",
    "editor": "Редактура уроков",
    "quiz_review": "Проверка вопросов и ключей",
    "repair": "Исправление вопросов и условий",
    "recheck": "Перепроверка исправленных уроков",
    "translation": "Перевод курса",
}

MODELS = frozenset({"deepseek", "chatgpt_reserve", "asus_deepseek", "asus_qwen", "asus_qwen_gx10"})


ASUS = {"asus_deepseek": "DeepSeek-V4.1-Flash-1017", "asus_qwen": "Qwen4-35B-A3B",
        "asus_qwen_gx10": "Qwen4-35B-A3B-GX10"}
LABELS = {"deepseek": "DeepSeek · платный", "chatgpt_reserve": "Luna 6",
          "asus_deepseek": "DeepSeek · ASUS", "asus_qwen": "Qwen4 · GPU", "asus_qwen_gx10": "Qwen4 · GX10"}


def normalize(value: object) -> dict[str, list[str]]:
    if not isinstance(value, dict) or set(value) - STAGES.keys():
        raise ValueError("invalid_stage")
    out: dict[str, list[str]] = {}
    for stage, ids in value.items():
        if (not isinstance(ids, list) or not ids or not all(type(i) is str and i in MODELS for i in ids)
                or len(set(ids)) != len(ids)):
            raise ValueError("invalid_stage_models")
        out[stage] = list(ids)
    return out


def environment() -> dict[str, list[str]]:
    prefix = "KAMILYA_QUEUE_"
    raw = {k[len(prefix):].lower(): [item.strip() for item in v.split(",")]
           for k, v in os.environ.items() if k.startswith(prefix)}
    if "all" in raw:
        common = raw.pop("all")
        for stage in STAGES:
            raw.setdefault(stage, common)
    return normalize(raw)


def endpoint() -> str:
    # Deployment only. Do not permit arbitrary URLs, public hosts, credentials or query options.
    url = os.getenv("KAMILYA_ASUS_BASE_URL", "").rstrip("/")
    if not url:
        return ""
    parts = urlsplit(url)
    host = ip_address(parts.hostname or "")
    if (parts.scheme not in {"http", "https"} or parts.path != "/v1" or parts.username is not None
            or parts.query or parts.fragment or parts.port == 0
            or not any(host in ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10"))):
        raise ValueError("invalid_asus_endpoint")
    return url


class ManagedOrder(tuple[str, ...]):
    overrides: dict[str, list[str]]


def active_order(order: tuple[str, ...], manual: Any) -> ManagedOrder:
    value = ManagedOrder(order)
    value.overrides = {**environment(), **normalize(manual)}
    return value
