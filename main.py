# Phần A
# A1. PHÂN TÍCH INPUT / OUTPUT
# POST /auth/login
# Input: username, password (str)
# Output: JWT access token
# Lỗi: 401 sai thông tin, 403 tài khoản bị khóa
# GET /users/me
# Input: Bearer JWT
# Output: username, role, is_active
# Lỗi: 401 token lỗi/hết hạn, 403 tài khoản bị khóa

# GET /resources
# Input: Bearer JWT
# Output: danh sách tài nguyên
# Lỗi: 401 token lỗi/hết hạn

# GET /resources/{resource_id}
# Input: resource_id (int), Bearer JWT
# Output: chi tiết tài nguyên
# Lỗi: 401 token lỗi, 404 không tồn tại/chưa publish

# POST /resources
# Input: title, description, url (str), Bearer JWT
# Output: tài nguyên mới
# Lỗi: 401 token lỗi, 403 không phải Admin

# PATCH /resources/{resource_id}/publish
# Input: resource_id (int), Bearer JWT
# Output: tài nguyên đã publish
# Lỗi: 401, 403, 404

# DELETE /resources/{resource_id}
# Input: resource_id (int), Bearer JWT
# Output: thông báo xóa thành công
# Lỗi: 401, 403, 404

# GET /health
# Input: không có
# Output: trạng thái API
# Lỗi: không yêu cầu JWT


# A2. giải pháp
# - JWT được tạo khi đăng nhập, chứa sub, role, exp
# - JWT được giải mã bằng SECRET_KEY và kiểm tra exp
# - Current user được xác định bằng sub trong JWT và tìm user thật trong dữ liệu hệ thống
# - Không tin role trong JWT; lấy role từ user thật
# - get_current_user dùng để xác thực
# - get_current_admin dùng để kiểm tra quyền Admin
# - Middleware tạo X-Request-ID, X-Process-Time và ghi log
# - CORS chỉ cho phép localhost:3000 và localhost:5173
# - 401: chưa xác thực/token lỗi
# - 403: đã xác thực nhưng không có quyền/tài khoản bị khóa
# - 404: tài nguyên không tồn tại hoặc User truy cập
#   tài nguyên chưa publish

# A3. thiết kế các bước
# 1. Luồng đăng nhập:
# Client -> Login -> Kiểm tra username/password
# -> Kiểm tra is_active -> Tạo JWT -> Trả token
# 2. Luồng current user:
# Client -> Bearer Token -> Decode JWT -> Lấy sub
# -> Tìm user -> Kiểm tra is_active -> Trả user

# 3. Luồng kiểm tra Admin:
# Request -> get_current_user -> Lấy role thật
# -> Admin thì cho phép -> Không phải Admin thì 403

# 4. Luồng Middleware:
# Request -> Tạo Request ID -> Ghi thời gian
# -> Endpoint -> Tính thời gian -> Thêm headers -> Log -> Response

# 5. Luồng CORS:
# OPTIONS -> CORS Middleware -> Kiểm tra Origin
# -> localhost:3000 hoặc localhost:5173
# -> Cho phép preflight -> Request thật được thực hiện

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from middleware.request_middleware import request_middleware
from routers import auth, resources, users

app = FastAPI()
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
    ],
)


app.middleware("http")(request_middleware)


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(resources.router)

@app.get("/health",tags=["Health"],)
def health_check():
    return {
        "status": "ok",
        "message": "API đang hoạt động",
    }