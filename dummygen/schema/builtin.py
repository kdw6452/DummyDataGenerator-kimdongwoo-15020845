from .base import FieldSpec, SchemaSpec

BUILTIN_SCHEMAS: dict[str, SchemaSpec] = {
    "user": SchemaSpec(
        collection="users",
        fields=[
            FieldSpec(name="id", type="uuid"),
            FieldSpec(name="name", type="name"),
            FieldSpec(name="email", type="email"),
            FieldSpec(name="age", type="int", options={"min": 18, "max": 80}),
            FieldSpec(name="is_active", type="bool"),
            FieldSpec(name="created_at", type="date"),
        ],
    ),
    "product": SchemaSpec(
        collection="products",
        fields=[
            FieldSpec(name="id", type="uuid"),
            FieldSpec(name="name", type="text", options={"nb_sentences": 1}),
            FieldSpec(
                name="price",
                type="float",
                options={"min": 100.0, "max": 100000.0, "decimal_places": 2},
            ),
            FieldSpec(
                name="category",
                type="enum",
                options={"choices": ["전자", "의류", "식품", "가구", "스포츠"]},
            ),
            FieldSpec(name="stock", type="int", options={"min": 0, "max": 500}),
            FieldSpec(name="created_at", type="date"),
        ],
    ),
    "order": SchemaSpec(
        collection="orders",
        fields=[
            FieldSpec(name="id", type="uuid"),
            FieldSpec(name="user_id", type="uuid"),
            FieldSpec(name="product_id", type="uuid"),
            FieldSpec(name="quantity", type="int", options={"min": 1, "max": 10}),
            FieldSpec(
                name="total_price",
                type="float",
                options={"min": 100.0, "max": 1000000.0, "decimal_places": 2},
            ),
            FieldSpec(
                name="status",
                type="enum",
                options={"choices": ["pending", "paid", "shipped", "delivered", "cancelled"]},
            ),
            FieldSpec(name="ordered_at", type="date"),
        ],
    ),
}
