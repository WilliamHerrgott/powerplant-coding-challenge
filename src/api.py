from flask import Flask, request, abort
from payload import Payload
import logging
from logging.handlers import RotatingFileHandler
import werkzeug.exceptions

app = Flask(__name__)
app.config["DEBUG"] = True

@app.route('/productionplan', methods=['POST'])
def post():

    # Gets the json from the request
    reqData = request.get_json()

    # Checks if there is a json in the body and if that json contains a path
    if reqData:
        try:
            p = Payload(reqData)
            toJson = p.generatePower()

            app.logger.info('File created')
            return toJson, 201

        except FileNotFoundError as error:
            app.logger.error('The specified payload path is wrong.')
            return "The specified payload path is wrong.", 400
            
        except ValueError as error:
            app.logger.error(str(error))
            return str(error), 400
    
    else:
        app.logger.error('No payload path found in the body.')
        return "No payload path found in the body.", 400


if __name__ == "__main__":
    # Creates a logger file to see the different logs from the API
    handler = RotatingFileHandler('logger.log', maxBytes=10000, backupCount=1)
    handler.setLevel(logging.INFO)
    app.logger.addHandler(handler)
    
    # Runs flask app to port 8888
    app.run(host="localhost", port=8888)
