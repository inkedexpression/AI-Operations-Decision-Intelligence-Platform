# created an API with GET and POST

Day 3:

- where the GET and POST was bit confusicing ,
- but POST is the thing which creates somthing using the users information  ,
- while GET return somthing from backed what user have requested .

Day 4:

- created a POST method of inv 
- created GET method for fetching all the inv, inv status , inv with id 
- created PATCH to update the inv status
- learned how to save the id and increase them gradually 
- added RAM memory where all the investigation is stored
- added filtering of status and fetching the investigation by Query lib


Day 5:
- created postgresql schema and seed data 
- learent select , join , group by , order , performing aggrigation fun
- date truncating and seperating date and time 
- group by is bit confusing , but group is bit easy where i need to perform sum or count and want to group on category data 

Day 6:
- very confusing day , heavy and adv topic , where i had to connect python and psql and make seperate file so they can communicate and update 
- building model.py was easy part , where i had to mention how and what types of column needed

Day 7:
- data analysis was easy bcz of the previous experience.
- made filter acording to dates , category , products , region 
- did analysis on sales drop by month , region , products

Day 8:
- made redis caching for analysis summary 
- used GET , SET , DEL and TTL
- connected it to the endpoint 

Day 9:
# Authentication Notes

- **Authentication** checks who a user is. In this project, the user registers, logs in, and then uses a token to prove their identity.
- **`UserCreate`** describes the information sent during registration: email and password.
- **Password hash:** A scrambled version of the password saved in the database. The original password should not be stored.
- **`UserResponse`** describes the user details the API returns: ID and email. It leaves out the password.
- **`Token`** describes the login response. It contains an access token and its type, usually `bearer`.
- **Register:** The API checks whether the email is already used, hashes the password, and saves the user.
- **Login:** The API finds the user by email, checks the typed password against the saved hash, and returns a token if they match.
- **Bearer token:** A token the client sends with later requests in the `Authorization` header to identify the logged-in user.
- **`get_current_user`** reads the token, checks it, finds its user in the database, and returns that user. If the token is invalid or the user doesn’t exist, the API returns `401 Unauthorized`.
- **`Depends(...)`** tells FastAPI to get something the endpoint needs. For example, it gets the database session or runs `get_current_user` before the endpoint.
- **`GET /auth/me`** uses `get_current_user` to return the current user’s ID and email.

## Login flow

`Register → hash password → save user → login → verify password → return token → send token with later requests → identify user`


Day 10:
# Docker Command
Command	                            What it does
docker compose up -d	   Start everything in the background
docker compose logs -f     api	Follow the API's logs
docker compose ps         Show running services
docker compose down	      Stop and remove containers (data kept)
docker compose down -v	  Same, but also delete the data


## BASICS -------------------------------------------------------------------------------------------



# API and Database Notes

## API basics

- **API:** The part of my app that receives requests and sends back responses. `/docs` sends requests to the API; it does not access the database directly.
- **Endpoint:** An API address and the action it handles. For example, `GET /investigations/1` gets one investigation.
- **GET:** Ask the API to show data. The requested ID or filters can be in the URL.
- **POST:** Send data to the API, often to create a record.
- **Request body:** The data sent with a request, usually as JSON.
- **`body: InvestigationCreate`:** `InvestigationCreate` describes and validates the incoming data; `body` holds the actual data I sent.
- **Response model:** Describes the shape of the data the API sends back. It does not save data.

## Query parameters

A query parameter is extra information in the URL after `?`, such as:

`/investigations?status=completed`

`Query(...)` tells FastAPI to read that value from the URL. FastAPI uses the parameter’s type to show choices in `/docs`.

In `InvestigationStatus | None = Query(default=None, ...)`:

- `| None` means the value can be a status or no value.
- `default=None` means it is empty if I don’t provide it.
- `alias="status"` makes the URL parameter’s name `status`.

## Database basics

- **Database:** Stores data so it remains after the app restarts.
- **Table:** Like a spreadsheet; columns describe information and rows hold records.
- **Database model:** A Python class that describes a database table.
- **Database session (`db`):** A temporary connection used by an API request to read or change database records.
- **`db.add(...)`:** Stages a new record to be saved.
- **`db.commit()`:** Saves the change to the database.
- **`db.get(Model, id)`:** Looks up a record by its ID.
- A **foreign key** links a row to a row in another table. For example, a finding’s `investigation_id` links it to its investigation.

## SQL

- Use **`JOIN`** when the information needed is in different tables, such as sales in one table and product names in another.
- Use **`GROUP BY`** when I need a separate total for each group, such as total revenue per region.
- Use `SUM(...)` to add values within each group.
- Use `ORDER BY` to sort results. It does not create groups.

## Redis

Redis is a fast place to keep temporary data in memory. My app can check Redis for a recent result before recalculating it. PostgreSQL is the main long-term storage; Redis is an optional speed helper.

## Login basics

- Store a **password hash**, not the original password.
- A **token** is issued after successful login and sent with later requests to identify the user.
- `get_current_user` reads the token, checks it, and finds the matching user.