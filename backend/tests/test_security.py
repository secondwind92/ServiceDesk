import os
os.environ.setdefault('DATABASE_URL','sqlite://')
os.environ.setdefault('JWT_SECRET','test-only-'+'x'*64)
from main import credential_stamp, limit_login, staff, admin, User
from fastapi import HTTPException
import pytest

def test_password_change_revokes_stamp():
    u=User(username='test',role='employee',password_hash='old')
    old=credential_stamp(u)
    u.password_hash='new'
    assert old!=credential_stamp(u)

def test_login_limit():
    for _ in range(10): limit_login('test-ip')
    with pytest.raises(HTTPException) as e: limit_login('test-ip')
    assert e.value.status_code==429

def test_employee_cannot_access_staff_or_admin():
    u=User(username='test',role='employee',password_hash='unused')
    for guard in (staff,admin):
        with pytest.raises(HTTPException) as e: guard(u)
        assert e.value.status_code==403
