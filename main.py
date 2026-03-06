from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from supertokens_python import init, InputAppInfo, SupertokensConfig
from supertokens_python.recipe import emailpassword, session
from supertokens_python.recipe.session.framework.fastapi import verify_session
from supertokens_python.recipe.session import SessionContainer
from supertokens_python.framework.fastapi import get_middleware
import os
from dotenv import load_dotenv

load_dotenv()

# SuperTokens configuration
init(
    app_info=InputAppInfo(
        app_name=os.getenv("SUPERTOKENS_APP_NAME", "MyApp"),
        api_domain=os.getenv("SUPERTOKENS_API_DOMAIN", "http://localhost:8000"),
        website_domain=os.getenv("SUPERTOKENS_WEBSITE_DOMAIN", "http://localhost:3000"),
        api_base_path="/auth",
        website_base_path="/auth"
    ),
    supertokens_config=SupertokensConfig(
        connection_uri=os.getenv("SUPERTOKENS_CONNECTION_URI", "http://localhost:3567"),
        api_key=os.getenv("SUPERTOKENS_API_KEY")  # TODO: insert real value
    ),
    framework='fastapi',
    recipe_list=[
        emailpassword.init(),
        session.init()
    ],
    mode='asgi'
)

app = FastAPI(title="SuperTokens Authentication API")

# Add SuperTokens middleware
app.add_middleware(get_middleware())

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("SUPERTOKENS_WEBSITE_DOMAIN", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to the API", "authentication": "SuperTokens"}

@app.get("/api/v1/user/profile")
async def get_user_profile(session: SessionContainer = Depends(verify_session())):
    user_id = session.get_user_id()
    return {
        "user_id": user_id,
        "user_email": session.get_access_token_payload().get("email", "Unknown"),
        "user_role": "user"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
