# Phân tích thêm về chất lượng mã nguồn (Code Smell)
# Sai nguyên tắc Fail-Fast ("Đúng thì return - Sai thì raise"):
# Đúng ra, ngay khi phát hiện not order hoặc status sai, hệ thống phải ném ra Exception (VD: raise HTTPException(...)) để ép FastAPI cắt ngang luồng xử lý và trả về lỗi HTTP chuẩn xác. Việc dùng print() hoặc return {"error": ...} là tư duy viết code kịch bản cũ, không phù hợp với REST API.
# Hardcode (Magic Strings):
# Mảng ["PENDING", "SHIPPING", "DELIVERED"] nằm lơ lửng trong logic code là "Magic Strings". Nếu sau này hệ thống thêm trạng thái "CANCELED", bạn sẽ phải đi mò mẫm khắp các logic if/else để cập nhật. Pydantic hỗ trợ Enum, hãy tận dụng nó để giới hạn input ngay trong class StatusUpdate.

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from enum import Enum

app = FastAPI()

# Giả lập Database
orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"},
]


# 1. Loại bỏ "Magic String" bằng cách định nghĩa Enum cho trạng thái
class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"


# 2. Sử dụng Enum trong Pydantic Model để tự động validate (Fail Fast)
class StatusUpdate(BaseModel):
    status: OrderStatus


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!"
        )
    return order


@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    # Tìm kiếm đơn hàng
    order = next((o for o in orders_db if o["id"] == order_id), None)

    # 3. SAI THÌ RAISE: Bắn lỗi 404 ngay lập tức nếu không tìm thấy đơn, cắt đứt luồng chạy
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!"
        )

    # Logic validate ["PENDING", "SHIPPING", "DELIVERED"] không cần viết ở đây nữa.
    # FastAPI & Pydantic đã chặn lỗi "status sai" từ cửa ngõ và tự động trả về lỗi 422 (Unprocessable Entity).

    # 4. ĐÚNG THÌ XỬ LÝ & RETURN
    order["status"] = data.status.value  # Cập nhật trạng thái mới

    return {"statusCode": 200, "message": "Cập nhật thành công", "data": order}
