$p = &{python -V} 2>&1

$version = if($p -is [System.Management.Automation.ErrorRecord]) {
    $p.Exception.Message
}
else  {
    $p
}

if ($version -match "Python 3.") {
    Write-Host("Creating virtual environment...")
    py -3 -m venv venv
    Write-Host "Virtual environment created." -ForegroundColor Green

    Write-Host "Activating virtual environment..."
    .\venv\Scripts\activate
    Write-Host "Activated." -ForegroundColor Green

    Write-Host "Installing the requirements..."
    pip install -r requirements.txt
    Write-Host "All the requirements are installed." -ForegroundColor Green

} else {
    Write-Host "Please use Python 3." -ForegroundColor Red
    return 
}