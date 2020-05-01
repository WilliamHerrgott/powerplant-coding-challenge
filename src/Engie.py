from flask import Flask, request, jsonify
from ReadJson import openFile

app = Flask(__name__)

@app.route('/', methods=['POST'])
def hello_world():
    toJson = openFile()
    return toJson, 201