"""Link utility functions"""
import shortuuid
import validators
from database import db
import config

def generate_short_code(length=6):
    """Generate unique short code"""
    return shortuuid.ShortUUID().random(length=length)

async def create_short_link(user_id, url, custom_code=None):
    """Create a short link"""
    if not validators.url(url):
        return {'success': False, 'error': 'Invalid URL'}
    
    code = custom_code if custom_code else generate_short_code()
    
    link_id = db.create_link(user_id, code, url)
    
    if link_id:
        return {'success': True, 'code': code, 'link_id': link_id}
    else:
        return {'success': False, 'error': 'Failed to create link'}
