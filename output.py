#2026-2027 Programacao 1 (26701)

from copy import deepcopy
from pathlib import Path


def timeToMinutes(time):
    """Converts a time in h:mm notation to minutes."""
    hour, minute = time.split("h")
    return int(hour) * 60 + int(minute)


def getOutputPath(fileName):
    """Creates the output<period> folder and returns the output path."""
    fileName = Path(fileName).name
    stem = Path(fileName).stem
    dashPosition = stem.rfind("-")

    if dashPosition < 2:
        raise ValueError(f"Invalid output filename: {fileName}")

    period = stem[dashPosition - 2:dashPosition + 3]
    outputFolder = Path(__file__).resolve().parent / f"output{period}"
    outputFolder.mkdir(exist_ok=True)

    return outputFolder / fileName


def writeRecords(records, fileName, header, sectionName, sortKey):
    """Sorts and writes records with their header and section heading."""
    records = deepcopy(records)
    records.sort(key=sortKey)

    lines = [
        header.rstrip("\n"),
        sectionName,
    ]
    lines.extend(
        ", ".join(map(str, record))
        for record in records
    )

    outputPath = getOutputPath(fileName)
    outputPath.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def writeDriversFile(drivers, fileName, header):
    """Writes drivers in alphabetical order."""
    records = [
        [driverName] + list(driverData)
        for driverName, driverData in drivers.items()
    ]

    writeRecords(
        records,
        fileName,
        header,
        "Collaborators:",
        lambda record: record[0],
    )


def writeVehiclesFile(vehicles, fileName, header):
    """Writes vehicles by brand and then by plate."""
    records = [
        [
            vehicleData[0],
            plate,
            vehicleData[1],
            vehicleData[2],
        ]
        for plate, vehicleData in vehicles.items()
    ]

    writeRecords(
        records,
        fileName,
        header,
        "Vehicles:",
        lambda record: (record[0], record[1]),
    )


def writeServicesFile(services, fileName, header):
    """Writes services by end time and then by vehicle plate."""
    writeRecords(
        services,
        fileName,
        header,
        "Services:",
        lambda service: (
            timeToMinutes(service[4]),
            service[0],
        ),
    )
