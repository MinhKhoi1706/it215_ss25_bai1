# 1. kiểm tra họ tên sai
# code full_name == "" không bắt được trường hợp chỉ có khoảng trắng.
# cần dùng full_name.strip().

# 2. kiểm tra email chưa có
# email có thể rỗng hoặc không có ký tự @.
# cần kiểm tra email cơ bản.

# 3. kiểm tra số điện thoại sai
# len(phone) < 10 chỉ kiểm tra độ dài.
# số điện thoại có chữ vẫn được chấp nhận.
# cần dùng phone.isdigit() và kiểm tra đúng 10 số.

# 4. chưa kiểm tra định dạng file
# file PDF hoặc các file khác vẫn được lưu.
# chỉ cho phép JPG và PNG.

# 5. chưa kiểm tra kích thước file
# file lớn hơn 2 MB vẫn được lưu.
# cần kiểm tra kích thước trước khi ghi file.

# 6. sử dụng trực tiếp tên file người dùng gửi
# hai người có thể upload cùng tên và file trước sẽ bị ghi đè.
# cần tạo tên file mới bằng UUID.

# 7. lưu file trước khi đảm bảo dữ liệu hợp lệ
# nếu kiểm tra dữ liệu không đầy đủ thì file có thể đã được lưu.
# cần kiểm tra tất cả dữ liệu trước rồi mới ghi file.

# test case 1
# dữ liệu: full_name = "   "
# hiện tại: 200 OK
# mong đợi: 400 Bad Request
# nguyên nhân: không dùng strip() để loại bỏ khoảng trắng.

# test case 2
# dữ liệu: phone = "09876abcde"
# hiện tại: 200 OK
# mong đợi: 400 Bad Request
# nguyên nhân: chỉ kiểm tra độ dài, không kiểm tra toàn số.

# test case 3
# dữ liệu: avatar = "student-profile.pdf"
# hiện tại: 200 OK
# mong đợi: 400 Bad Request
# nguyên nhân: chưa kiểm tra phần mở rộng file.

# test case 4
# dữ liệu: file có kích thước hơn 2 MB
# hiện tại: 200 OK
# mong đợi: 413 Payload Too Large
# nguyên nhân: chưa kiểm tra kích thước file.

# test case 5
# dữ liệu: hai sinh viên cùng upload "avatar.jpg"
# hiện tại: file sau ghi đè file trước.
# mong đợi: hai file có tên khác nhau.
# nguyên nhân: sử dụng trực tiếp avatar.filename.

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status

app = FastAPI()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_COURSES = [
    "Python Basic",
    "FastAPI",
    "Data Analysis",
]

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".png",
}

MAX_FILE_SIZE = 2 * 1024 * 1024


@app.post("/students/register")
async def register_student(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    course: str = Form(...),
    avatar: UploadFile = File(...),
):
    full_name = full_name.strip()
    email = email.strip()
    phone = phone.strip()
    course = course.strip()

    if not full_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Full name is required",
        )

    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email",
        )

    if not phone.isdigit() or len(phone) != 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid phone number",
        )

    if course not in ALLOWED_COURSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is not available",
        )

    original_name = avatar.filename or ""
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPG and PNG files are allowed",
        )

    content = await avatar.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size must not exceed 2 MB",
        )

    new_filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / new_filename

    with open(file_path, "wb") as file:
        file.write(content)

    return {
        "success": True,
        "message": "Registration successful",
        "data": {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "course": course,
            "avatar": str(file_path),
        },
    }