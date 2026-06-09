from models.user import User

from services.user_service import (get_users as service_get_users)
def register_tools(mcp):
    @mcp.tool()
    async def get_users():
        users = await service_get_users()
        return [u.model_dump() for u in users]