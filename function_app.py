import azure.functions as func
import json

app = func.FunctionApp()

# Sample data (in memory only, resets when the app restarts)
USERS = [
    {
        "id": 1,
        "name": "Priyanshu",
        "email": "priyanshu@example.com",
        "role": "DevOps Engineer"
    },
    {
        "id": 2,
        "name": "Ravi",
        "email": "ravi@example.com",
        "role": "Python Developer"
    },
    {
        "id": 3,
        "name": "Kiran",
        "email": "kiran@example.com",
        "role": "Cloud Engineer"
    }
]


def json_response(body, status_code=200):
    return func.HttpResponse(
        json.dumps(body),
        status_code=status_code,
        mimetype="application/json"
    )


# --------------------------------------------------
# 1. Hello Function
# URL: GET /api/hello  or  /api/hello?name=Priyanshu
# --------------------------------------------------
@app.route(
    route="hello",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def hello(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name")

    if name:
        message = f"Hello {name}! Azure Function is working."
    else:
        message = "Hello! Azure Function is working."

    return func.HttpResponse(message, status_code=200)


# --------------------------------------------------
# 2. Get All Users
# URL: GET /api/users
# --------------------------------------------------
@app.route(
    route="users",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def get_users(req: func.HttpRequest) -> func.HttpResponse:
    return json_response(USERS)


# --------------------------------------------------
# 3. Get User By ID
# URL: GET /api/users/1
# --------------------------------------------------
@app.route(
    route="users/{user_id}",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def get_user(req: func.HttpRequest) -> func.HttpResponse:
    user_id = req.route_params.get("user_id")

    user = next((u for u in USERS if str(u["id"]) == user_id), None)

    if user is None:
        return json_response(
            {"error": "User not found", "user_id": user_id},
            404
        )

    return json_response(user)


# --------------------------------------------------
# 4. Create User
# URL: POST /api/users
# Body: {"name": "...", "email": "...", "role": "..."}
# --------------------------------------------------
@app.route(
    route="users",
    methods=["POST"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def create_user(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
    except ValueError:
        return json_response({"error": "Invalid JSON"}, 400)

    if not isinstance(data, dict):
        return json_response({"error": "JSON body must be an object"}, 400)

    name = data.get("name")
    email = data.get("email")
    role = data.get("role")

    if not name or not email or not role:
        return json_response(
            {"error": "name, email and role are required"},
            400
        )

    new_user = {
        "id": max(u["id"] for u in USERS) + 1,
        "name": name,
        "email": email,
        "role": role
    }
    USERS.append(new_user)

    return json_response(
        {"message": "User created successfully", "user": new_user},
        201
    )
