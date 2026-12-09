#2026-2027 Programacao 1 (26701)

from copy import deepcopy


DAILY_LIMIT = 300
MINIMUM_AUTONOMY = 15
DRIVER_WARNING = 30
RECHARGE_TIME = 60
WORKDAY_START = 9 * 60


def timeToMinutes(time):
    """Converts a time in h:mm notation to minutes."""
    hour, minute = time.split("h")
    return int(hour) * 60 + int(minute)


def minutesToTime(minutes):
    """Converts minutes since midnight to h:mm notation."""
    return f"{minutes // 60:02d}h{minutes % 60:02d}"


def updateServices(vehicles, reservations, waiting4Serv, waiting4Vehic,
                   drivers=None):
    """Assigns available drivers and vehicles to reserved services."""
    vehicles = deepcopy(vehicles)
    reservations = deepcopy(reservations)
    waiting4Serv = deepcopy(waiting4Serv)

    waitingQueue = sorted(
        deepcopy(waiting4Vehic),
        key=lambda driver: (timeToMinutes(driver[1]), driver[0]),
    )

    reservations.sort(
        key=lambda reservation: (
            timeToMinutes(reservation[1]),
            -timeToMinutes(reservation[2]),
            reservation[0],
        )
    )

    drivers = deepcopy(drivers) if drivers is not None else {}
    driverStates = {}

    for service in waiting4Serv:
        driverName = service[1]
        plate = service[0]

        if service[7] == "terminates" or plate not in vehicles:
            continue

        availableTime = timeToMinutes(service[4])
        if service[7] == "charges":
            availableTime += RECHARGE_TIME

        driverStates[driverName] = {
            "plate": plate,
            "availableTime": availableTime,
            "accumulatedTime": timeToMinutes(service[8]),
            "autonomy": int(service[9]),
            "kilometers": int(service[10]),
        }

    assignedVehicles = {
        state["plate"] for state in driverStates.values()
    }
    availableVehicles = set(vehicles) - assignedVehicles
    vehicleAvailableTime = {
        plate: WORKDAY_START for plate in availableVehicles
    }

    services = []

    def assignWaitingDrivers(currentTime):
        """Assigns free vehicles to arrived drivers in queue order."""
        while availableVehicles:
            eligibleIndex = None

            for index, (driverName, arrivalTime) in enumerate(waitingQueue):
                if timeToMinutes(arrivalTime) > currentTime:
                    break
                if driverName not in driverStates:
                    eligibleIndex = index
                    break

            if eligibleIndex is None:
                return

            driverName, arrivalTime = waitingQueue.pop(eligibleIndex)
            plate = min(
                availableVehicles,
                key=lambda vehicle: (
                    vehicleAvailableTime[vehicle],
                    vehicle,
                ),
            )

            assignmentTime = max(
                timeToMinutes(arrivalTime),
                vehicleAvailableTime[plate],
            )

            if assignmentTime > currentTime:
                waitingQueue.insert(
                    eligibleIndex,
                    (driverName, arrivalTime),
                )
                return

            availableVehicles.remove(plate)
            vehicleData = vehicles[plate]
            driverData = drivers.get(driverName, [arrivalTime, "00h00"])

            driverStates[driverName] = {
                "plate": plate,
                "availableTime": assignmentTime,
                "accumulatedTime": timeToMinutes(driverData[1]),
                "autonomy": int(vehicleData[1]),
                "kilometers": int(vehicleData[2]),
            }

            services.append([
                plate,
                driverName,
                "_no_client_",
                minutesToTime(assignmentTime),
                minutesToTime(assignmentTime),
                "_no_circuit_",
                0,
                "standby",
            ])

    for reservation in reservations:
        clientName, startTime, endTime, circuit, distance = reservation
        startMinutes = timeToMinutes(startTime)
        endMinutes = timeToMinutes(endTime)
        distance = int(distance)
        duration = endMinutes - startMinutes

        assignWaitingDrivers(startMinutes)

        candidates = [
            (driverName, state)
            for driverName, state in driverStates.items()
            if (
                state["availableTime"] <= startMinutes
                and state["accumulatedTime"] + duration <= DAILY_LIMIT
            )
        ]

        if not candidates:
            continue

        candidates.sort(
            key=lambda candidate: (
                candidate[1]["availableTime"],
                candidate[0],
            )
        )
        driverName, state = candidates[0]
        plate = state["plate"]

        remainingAutonomy = (
            state["autonomy"] - state["kilometers"] - distance
        )

        if remainingAutonomy < MINIMUM_AUTONOMY:
            status = "charges"
        elif (
            DAILY_LIMIT - state["accumulatedTime"] - duration
            < DRIVER_WARNING
        ):
            status = "terminates"
        else:
            status = "continues"

        services.append([
            plate,
            driverName,
            clientName,
            startTime,
            endTime,
            circuit,
            distance,
            status,
        ])

        state["accumulatedTime"] += duration
        state["kilometers"] += distance

        if status == "continues":
            state["availableTime"] = endMinutes

        elif status == "charges":
            returnTime = endMinutes + RECHARGE_TIME
            state["availableTime"] = returnTime
            state["kilometers"] = 0

            services.append([
                plate,
                driverName,
                "_no_client_",
                minutesToTime(returnTime),
                minutesToTime(returnTime),
                "_no_circuit_",
                0,
                "standby",
            ])

        else:  # terminates
            del driverStates[driverName]
            availableVehicles.add(plate)
            vehicleAvailableTime[plate] = endMinutes
            assignWaitingDrivers(endMinutes)

    services.sort(
        key=lambda service: (
            timeToMinutes(service[4]),
            service[0],
        )
    )
    return services


def updateDrivers(services, drivers):
    """Returns drivers with their accumulated time updated."""
    updatedDrivers = {}

    for driverName, driverData in sorted(drivers.items()):
        startTime = driverData[0]
        accumulatedTime = timeToMinutes(driverData[1])

        for service in services:
            if service[7] == "standby" or service[1] != driverName:
                continue

            accumulatedTime += (
                timeToMinutes(service[4]) - timeToMinutes(service[3])
            )

        accumulatedTime = min(accumulatedTime, DAILY_LIMIT)
        updatedDrivers[driverName] = [
            startTime,
            minutesToTime(accumulatedTime),
        ]

    return updatedDrivers


def updateVehicles(services, vehicles):
    """Returns vehicles with accumulated kilometers updated."""
    updatedVehicles = {}

    for plate, vehicleData in vehicles.items():
        brand = vehicleData[0]
        autonomy = int(vehicleData[1])
        accumulatedKilometers = int(vehicleData[2])

        plateServices = [
            service
            for service in services
            if service[0] == plate and service[7] != "standby"
        ]
        plateServices.sort(
            key=lambda service: (
                timeToMinutes(service[4]),
                timeToMinutes(service[3]),
            )
        )

        for service in plateServices:
            accumulatedKilometers += int(service[6])
            if service[7] == "charges":
                accumulatedKilometers = 0

        updatedVehicles[plate] = [
            brand,
            autonomy,
            accumulatedKilometers,
        ]

    return updatedVehicles
