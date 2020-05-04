# powerplant-coding-challenge

In order to lauch that application you should first use one of the provided installation scripts.
Be sure to have Python 3.

## If on Windows:
Launch the script named *install_windows.ps1* with the following command:
`.\install_windows.ps1`

This will create the virtual environment, source it and install all the requirements.

### If this script does't work:
If the script doesn't work, you can use those following commands:
```
$ py -3 -m venv venv
$ .\venv\Scripts\activate
$ pip install -r requirements.txt
```

## If on Linux (Debian):
Launch the script named *install_linux.sh* with the following command:
`source ./install_linux.sh`

This will check if pip is installed and install it otherwise. It will then create the virtual environment, source it and install all the requirements.

### If this script does't work:
If the script doesn't work, you can use those following commands:
```
> python3 -m venv venv
> source venv/bin/activate
> pip install -r requirements.txt
```

## To lauch the project:
Use the command: `python ./src/api.py`. Be sure to have the virtual environment enabled, otherwise you won't be able to run this command.
This command will launch the api and grant you the access to the route: `{POST} http://localhost:5000/api/payload`.
Using Insomnia or Postman, include a body to the request like the following to specify where the payload file is:
```
{
"payload_path": "payloads/payload1.json"
}
```

If no mistake is caught during this process, the result file will be generated and can be found in the directory named: `result`

## Unit test
You can run the unit tests with the following command: `python ./src/test.py`
