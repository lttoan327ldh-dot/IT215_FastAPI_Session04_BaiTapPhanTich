"""
API đăng ký học viên - POST /students
Sử dụng FastAPI + Pydantic để validate dữ liệu đầu vào.

"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

app = FastAPI(title="Student Registration API")


# ---------------------------------------------------------
# 1. Schema (Giải pháp: Pydantic Model)
# ---------------------------------------------------------
class StudentCreate(BaseModel):
    full_name: str = Field(..., min_length=3, description="Họ tên học viên")
    email: EmailStr = Field(..., description="Email học viên")
    age: int = Field(..., gt=0, le=100, description="Tuổi học viên")
    course: str = Field(..., min_length=1, description="Khóa học đăng ký")
    phone: str = Field(..., min_length=1, description="Số điện thoại")

    @field_validator("full_name")
    @classmethod
    def full_name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("full_name không được để trống")
        return v.strip()


class StudentOut(StudentCreate):
    """Dữ liệu trả về cho client sau khi tạo thành công."""
    pass


# ---------------------------------------------------------
# 2. "Database" giả lập trong bộ nhớ
# ---------------------------------------------------------
students_db: list[dict] = []
existing_emails: set[str] = {"existing@gmail.com"}  # seed sẵn để test Bẫy 3


# ---------------------------------------------------------
# 3. Custom exception handler cho lỗi validate (Bẫy 1, Bẫy 2)
#    -> Trả về lỗi rõ ràng theo từng field thay vì format mặc định khó đọc
# ---------------------------------------------------------
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = err["loc"][-1]
        errors.append({"field": field, "message": err["msg"]})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": errors},
    )


# ---------------------------------------------------------
# 4. API đăng ký học viên
# ---------------------------------------------------------
@app.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate):
    # Bẫy 3: Email đã tồn tại
    if student.email in existing_emails:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email đã tồn tại trong hệ thống",
        )

    existing_emails.add(student.email)
    students_db.append(student.model_dump())

    return student


@app.get("/students")
def list_students():
    """Endpoint phụ trợ để kiểm tra dữ liệu đã lưu."""
    return {"total": len(students_db), "data": students_db}