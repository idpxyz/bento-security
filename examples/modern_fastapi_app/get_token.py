"""获取 M2M token 的脚本."""

import asyncio
import os

import httpx
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


async def get_m2m_token():
    """获取 M2M access token."""
    endpoint = os.getenv("LOGTO_ENDPOINT")
    client_id = os.getenv("LOGTO_APP_ID")
    client_secret = os.getenv("LOGTO_APP_SECRET")
    resource = os.getenv("LOGTO_RESOURCE")

    print("🔑 正在获取 M2M token...")
    print(f"   Endpoint: {endpoint}")
    print(f"   Client ID: {client_id}")
    print(f"   Resource: {resource}")
    print()

    token_url = f"{endpoint}/oidc/token"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                token_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "resource": resource,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )

            if response.status_code == 200:
                data = response.json()
                access_token = data.get("access_token")
                print("✅ Token 获取成功！")
                print()
                print("=" * 80)
                print("ACCESS TOKEN:")
                print("=" * 80)
                print(access_token)
                print("=" * 80)
                print()
                print("📋 使用方式：")
                print()
                print("curl 命令：")
                print("-" * 80)
                print(
                    f'curl -H "Authorization: Bearer {access_token}" \\\n'
                    f"     http://localhost:8000/api/v1/products/"
                )
                print("-" * 80)
                print()
                print("或者使用测试脚本：")
                print("-" * 80)
                print(f'export TOKEN="{access_token}"')
                print(
                    'curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/products/'
                )
                print("-" * 80)

                return access_token
            else:
                print("❌ 获取 token 失败！")
                print(f"   状态码: {response.status_code}")
                print(f"   响应: {response.text}")
                return None

        except Exception as e:
            print(f"❌ 请求失败: {e}")
            import traceback

            traceback.print_exc()
            return None


if __name__ == "__main__":
    asyncio.run(get_m2m_token())
