#2026-2027 Programacao 1 (26701)

import sys
from pathlib import Path

import getInfo
import outputStatus
import planning


def makeHeader(company, day, period):
    """Creates the standard output header."""
    startHour, endHour = period.split("-")

    return (
        "Company:\n"
        f"{company}\n"
        "Day:\n"
        f"{day}\n"
        "Period:\n"
        f"{startHour}h00 - {endHour}h00\n"
    )


def nextPeriodFileName(inputFileName, nextPeriod):
    """Replaces the period suffix in a filename."""
    inputPath = Path(inputFileName)
    stem = inputPath.stem
    oldPeriod = stem[-5:]

    if len(oldPeriod) != 5 or oldPeriod[2] != "-":
        raise ValueError(f"Invalid input filename: {inputFileName}")

    newStem = stem[:-5] + nextPeriod
    return newStem + inputPath.suffix


def update(nextPeriod, driversFileName, vehiclesFileName,
           servicesFileName, reservationsFileName):
    """Plans the next period and writes updated driver, vehicle and service files."""
    drivers = getInfo.readDriversFile(driversFileName)
    vehicles = getInfo.readVehiclesFile(vehiclesFileName)
    runningServices = getInfo.readServicesFile(servicesFileName)
    reservations = getInfo.readReservationsFile(reservationsFileName)

    waiting4Serv = getInfo.waiting4ServicesList(
        drivers,
        vehicles,
        runningServices,
    )
    waiting4Vehic = getInfo.waiting4VehiclesList(
        waiting4Serv,
        drivers,
    )

    updatedServices = planning.updateServices(
        vehicles,
        reservations,
        waiting4Serv,
        waiting4Vehic,
        drivers,
    )
    updatedDrivers = planning.updateDrivers(updatedServices, drivers)
    updatedVehicles = planning.updateVehicles(updatedServices, vehicles)

    company, day = getInfo.getCompanyAndDay(driversFileName)
    header = makeHeader(company, day, nextPeriod)

    outputDrivers = nextPeriodFileName(driversFileName, nextPeriod)
    outputVehicles = nextPeriodFileName(vehiclesFileName, nextPeriod)
    outputServices = nextPeriodFileName(servicesFileName, nextPeriod)

    outputStatus.writeDriversFile(
        updatedDrivers,
        outputDrivers,
        header,
    )
    outputStatus.writeVehiclesFile(
        updatedVehicles,
        outputVehicles,
        header,
    )
    outputStatus.writeServicesFile(
        updatedServices,
        outputServices,
        header,
    )


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print(
            "Usage: python eTVDE.py per driversFile vehiclesFile "
            "servicesFile reservationsFile",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        update(
            sys.argv[1],
            sys.argv[2],
            sys.argv[3],
            sys.argv[4],
            sys.argv[5],
        )
    except Exception as error:
        print(error, file=sys.stderr)
        sys.exit(1)
