If you pull down the repo and 
docker compose down
docker compose up --build -d

you should be able to go to localhost:8000/docs and see all the endpoints 

You do need a .env file for everything to run
#postgres configuration
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_DB=
DATABASE_URL=

APP_DB_USER=
APP_DB_PASSWORD=

#app configuration
JWT_SECRET=
JWT_ALGORITHM=
LLM_URL=
LLM_MODEL=
ACCESS_TOKEN_EXPIRES_MIN=
