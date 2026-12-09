#2026-2027 Programacao 1 (26701)

from pathlib import Path


DAILY_LIMIT = 300


def timeToMinutes(time):
    """Converts a time in h:mm notation to minutes."""
    hour, minute = time.split("h")
    return int(hour) * 60 + int(minute)


def readFileAndCheckHeader(fileName):
    """Reads a file and checks the period in its name and header."""
    with open(fileName, "r", encoding="utf-8") as inFile:
        lines = inFile.readlines()

    headerPeriod = ""
    for index, line in enumerate(lines):
        if line.strip() == "Period:" and index + 1 < len(lines):
            headerPeriod = lines[index + 1].strip()
            break

    stem = Path(fileName).stem
    dashPosition = stem.rfind("-")

    if dashPosition < 2:
        filePeriod = ""
    else:
        startHour = stem[dashPosition - 2:dashPosition]
        endHour = stem[dashPosition + 1:dashPosition + 3]
        filePeriod = f"{startHour}h00 - {endHour}h00"

    if headerPeriod != filePeriod:
        raise Exception(
            "File head error: scope inconsistency between name and "
            f"header in file {fileName}."
        )

    return lines


def readSection(lines, sectionName):
    """Reads comma-separated records following a section heading."""
    records = []
    sectionFound = False

    for line in lines:
        line = line.strip()

        if line == sectionName:
            sectionFound = True
            continue

        if sectionFound and line:
            records.append([field.strip() for field in line.split(",")])

    return records


def readDriversFile(fileName):
    """Reads drivers into a dictionary keyed by driver name."""
    lines = readFileAndCheckHeader(fileName)
    records = readSection(lines, "Collaborators:")

    return {
        record[0]: record[1:]
        for record in records
    }


def readVehiclesFile(fileName):
    """Reads vehicles into a dictionary keyed by vehicle plate."""
    lines = readFileAndCheckHeader(fileName)
    records = readSection(lines, "Vehicles:")
    vehicles = {}

    for record in records:
        vehicles[record[1]] = [
            record[0],
            int(record[2]),
            int(record[3]),
        ]

    return vehicles


def readServicesFile(fileName):
    """Reads services into a list of service records."""
    lines = readFileAndCheckHeader(fileName)
    records = readSection(lines, "Services:")

    for record in records:
        record[6] = int(record[6])

    return records


def readReservationsFile(fileName):
    """Reads reservations in the specified order."""
    lines = readFileAndCheckHeader(fileName)
    reservations = readSection(lines, "Reservations:")

    for reservation in reservations:
        reservation[4] = int(reservation[4])

    reservations.sort(
        key=lambda reservation: (
            timeToMinutes(reservation[1]),
            -timeToMinutes(reservation[2]),
            reservation[0],
        )
    )
    return reservations


def getCompanyAndDay(fileName):
    """Returns the company name and day from a file header."""
    lines = readFileAndCheckHeader(fileName)
    company = ""
    day = ""

    for index, line in enumerate(lines):
        if index + 1 >= len(lines):
            continue

        if line.strip() == "Company:":
            company = lines[index + 1].strip()
        elif line.strip() == "Day:":
            day = lines[index + 1].strip()

    return company, day


def waiting4ServicesList(drivers, vehicles, serv):
    """
    Keeps each active driver's latest service and appends the driver's
    accumulated time and vehicle battery information.
    """
    latestByDriver = {}

    for index, service in enumerate(serv):
        driverName = service[1]
        endMinutes = timeToMinutes(service[4])
        previous = latestByDriver.get(driverName)

        if previous is None or (endMinutes, index) >= previous[:2]:
            latestByDriver[driverName] = (
                endMinutes,
                index,
                service[:],
            )

    waitingList = []

    for driverName, (_, _, service) in latestByDriver.items():
        plate = service[0]

        if service[7] == "terminates":
            continue
        if driverName not in drivers or plate not in vehicles:
            continue

        waitingService = service[:]
        waitingService.extend([
            drivers[driverName][1],
            vehicles[plate][1],
            vehicles[plate][2],
        ])
        waitingList.append(waitingService)

    waitingList.sort(
        key=lambda service: (
            timeToMinutes(service[8]) != 0,
            timeToMinutes(service[4]),
            service[1],
        )
    )
    return waitingList


def waiting4VehiclesList(waiting4Serv, drivers):
    """
    Returns drivers without an assigned vehicle, ordered by arrival time.
    """
    activeDrivers = {
        service[1]
        for service in waiting4Serv
    }
    waitingList = []

    for driverName, driverData in drivers.items():
        accumulatedTime = timeToMinutes(driverData[1])

        if driverName not in activeDrivers and accumulatedTime < DAILY_LIMIT:
            waitingList.append((driverName, driverData[0]))

    waitingList.sort(
        key=lambda driver: (
            timeToMinutes(driver[1]),
            driver[0],
        )
    )
    return waitingList
