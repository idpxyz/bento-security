"""框架无关的抽象接口."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any


class RequestLike(ABC):
    """抽象的 HTTP 请求接口，框架无关.

    这个接口定义了认证所需的最小请求接口，
    可以被不同的 Web 框架实现（FastAPI、Django、Flask 等）。
    """

    @property
    @abstractmethod
    def headers(self) -> Mapping[str, str]:
        """获取请求头部.

        Returns:
            请求头部的映射，键值都是字符串
        """
        ...

    @property
    @abstractmethod
    def url(self) -> URLLike:
        """获取请求 URL.

        Returns:
            请求的 URL 对象
        """
        ...


class URLLike(ABC):
    """抽象的 URL 接口，框架无关."""

    @property
    @abstractmethod
    def scheme(self) -> str:
        """URL 协议 (http, https)."""
        ...

    @property
    @abstractmethod
    def hostname(self) -> str | None:
        """主机名."""
        ...

    @property
    @abstractmethod
    def port(self) -> int | None:
        """端口号."""
        ...

    @property
    @abstractmethod
    def path(self) -> str:
        """URL 路径."""
        ...


class FastAPIRequestAdapter(RequestLike):
    """FastAPI Request 到 RequestLike 的适配器."""

    def __init__(self, fastapi_request: Any):
        """初始化适配器.

        Args:
            fastapi_request: FastAPI 的 Request 对象
        """
        self._request = fastapi_request

    @property
    def headers(self) -> Mapping[str, str]:
        """获取请求头部."""
        return self._request.headers

    @property
    def url(self) -> URLLike:
        """获取请求 URL."""
        return FastAPIURLAdapter(self._request.url)


class FastAPIURLAdapter:
    """FastAPI URL 到 URLLike 的适配器."""

    def __init__(self, fastapi_url: Any):
        """初始化 URL 适配器.

        Args:
            fastapi_url: FastAPI 的 URL 对象
        """
        self._url = fastapi_url

    @property
    def scheme(self) -> str:
        """URL 协议."""
        return self._url.scheme

    @property
    def hostname(self) -> str | None:
        """主机名."""
        return self._url.hostname

    @property
    def port(self) -> int | None:
        """端口号."""
        return self._url.port

    @property
    def path(self) -> str:
        """URL 路径."""
        return self._url.path
