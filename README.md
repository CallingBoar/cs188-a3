# Weather Tool Forecasting (WTF)

This API allows users to register accounts and set however many different locations whose weather they would like to track. Locations are determined by latitude and longitude, and the weather forecast is determined by Open Meteo.

## How to run:

use the command
uv run cs188-a3

## Endpoints

### /

call the root to verify if the system works. It will return the forecast at the coordinates of Drake University.

### /profile

#### POST
Creates a user. Requires user_name and pass_word

#### GET
Login as a user

#### DELETE
Delete a user

### /all_locations

#### PUT
Adds a location to a user, returning that location's ID to the user. Requires latitiude (float between -90 and 90), and longitude (float between -180 and 180)

#### GET
Gets the forecast of all locations of the signed in user

### /locations/<int>

#### GET
Gets the forecast at one specified location, by location ID

#### PATCH
Updates the latitude and longitude at a specified location

#### DELETE
Deletes a location