from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.user import User
from app.schemas.order import OrderCreate, OrderOut

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(
    order_in: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Buyurtma yaratish - bu yerda muhim biznes qoidalar bor:
    1. Har bir mahsulot mavjudligini tekshiramiz
    2. Omborda yetarli son borligini tekshiramiz
    3. Narxni buyurtma vaqtidagi narx bo'yicha "muzlatamiz" (price_at_purchase),
       chunki keyinchalik mahsulot narxi o'zgarsa ham, eski buyurtma narxi
       o'zgarmasligi kerak - bu real e-commerce'larda muhim tamoyil.
    4. Stock'ni kamaytiramiz.
    Bularning barchasi bitta DB tranzaksiyasida bo'lishi kerak - yoki hammasi
    muvaffaqiyatli, yoki hech narsa saqlanmaydi (atomicity).
    """
    if not order_in.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Buyurtmada kamida bitta mahsulot bo'lishi kerak",
        )

    total_price = 0
    order_items_to_create = []

    for item in order_in.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Mahsulot topilmadi: id={item.product_id}",
            )
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"'{product.name}' mahsulotidan omborda yetarli son yo'q "
                       f"(mavjud: {product.stock}, so'ralgan: {item.quantity})",
            )

        total_price += product.price * item.quantity
        product.stock -= item.quantity

        order_items_to_create.append(
            OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                price_at_purchase=product.price,
            )
        )

    order = Order(user_id=current_user.id, total_price=total_price)
    order.items = order_items_to_create

    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("/", response_model=list[OrderOut])
def list_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Foydalanuvchi faqat o'zining buyurtmalarini ko'ra oladi."""
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.user_id == current_user.id)
        .all()
    )


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id, Order.user_id == current_user.id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Buyurtma topilmadi")
    return order
