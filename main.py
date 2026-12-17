import json

class Driver:
    """Базовый класс водителя"""

    def __init__(self, trip_id, driver_name, distance_km, fuel_liters):
        self.__trip_id = trip_id
        self.driver_name = driver_name
        self.distance_km = float(distance_km)
        self.fuel_liters = float(fuel_liters)

    def get_trip_id(self):
        return self.__trip_id

    def __str__(self):
        return f'{self.__trip_id}: {self.driver_name}, {self.distance_km}, {self.fuel_liters}'

    def __eq__(self, other):
        if isinstance(other, Driver):
            return self.__trip_id == other.get_trip_id()
        return False


class Vehicle(Driver):
    """Дочерний класс машины"""
    def __init__(self, trip_id, driver_name, distance_km, fuel_liters, vehicle_plate, vehicle_type, start_location, end_location, start_datetime, end_datetime, cargo_kg):
        super().__init__(trip_id, driver_name, distance_km, fuel_liters)
        self.vehicle_plate = vehicle_plate
        self.vehicle_type = vehicle_type
        self.start_location = start_location
        self.end_location = end_location
        self.start_datetime = start_datetime
        self.end_datetime = end_datetime
        if cargo_kg is not None:
            self.cargo_kg = float(cargo_kg)
        else:
            self.cargo_kg = None


def read_json(filename):
    # Читает файл с данными и выгружает их
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            return json.load(file)
    except json.JSONDecodeError:
        print('Ошибка формата JSON')
        return []
    except FileNotFoundError:
        print('Файл не найден')
        return []
    except Exception as e:
        print(e)
        return []


def save_json(filename, data):
    # Записывает данные в другой файл
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
    except Exception as e:
        print(e)

def main(filename):

    data = read_json(filename)

    trips = []

    for item in data:
        try:
            trip = Vehicle(
                item['trip_id'],
                item['driver_name'],
                item['distance_km'],
                item['fuel_liters'],
                item['vehicle_plate'],
                item['vehicle_type'],
                item['start_location'],
                item['end_location'],
                item['start_datetime'],
                item['end_datetime'],
                item['cargo_kg']
            )
            trips.append(trip)
        except (KeyError, ValueError, TypeError) as e:
            print(e)

    # проверка __str__ и __eq__
    if len(trips) > 0:
        print(trips[0])
    if len(trips) > 1:
        print(trips[0] == trips[1])

    trips_type = {'Truck': 0, 'Van': 0, 'Sedan': 0}
    fuel_type = {'Truck': 0.0, 'Van': 0.0, 'Sedan': 0.0}
    dist_type = {'Truck': 0.0, 'Van': 0.0, 'Sedan': 0.0}
    drivers_distances = {}
    plate_cargo = {}
    uniq_plates = []


    for trip in trips:
        # сохраняет все типы поездок по типы машины
        v_type = trip.vehicle_type
        if v_type in trips_type:
            trips_type[v_type] += 1
        else:
            trips_type[v_type] = 1
            fuel_type[v_type] = 0.0
            dist_type[v_type] = 0.0

        fuel_type[v_type] += trip.fuel_liters
        dist_type[v_type] += trip.distance_km

        # сохраняет всех водителей и расстояние, которое они проехали
        driver = trip.driver_name
        if driver in drivers_distances:
            drivers_distances[driver] += trip.distance_km
        else:
            drivers_distances[driver] = trip.distance_km

        # сохраняет уникальные машины
        plate = trip.vehicle_plate
        if plate not in uniq_plates:
            uniq_plates.append(plate)

        # сохраняет сумму перевозок каждой машины
        if trip.cargo_kg is not None:
            if plate in plate_cargo:
                plate_cargo[plate] += trip.cargo_kg
            else:
                plate_cargo[plate] = trip.cargo_kg

    # находит лучшего водителя
    best_driver = None
    best_distance = 0.0
    for name, total in drivers_distances.items():
        if total > best_distance:
            best_distance = total
            best_driver = name

    # находит среднее потраченное колчество топлива
    avg_fuel = {}
    for v_type in trips_type:
        if dist_type[v_type] > 0:
            avg_val = (fuel_type[v_type] / dist_type[v_type]) * 100
            avg_fuel[v_type] = round(avg_val, 2)
        else:
            avg_fuel[v_type] = 0.0

    # находит машину, которая перевезла больше всех
    best_plate = None
    best_cargo = 0.0
    for plate, cargo in plate_cargo.items():
        if cargo > best_cargo:
            best_cargo = cargo
            best_plate = plate

    answers = {
        'trips_type': trips_type,
        'best_driver': {'name': best_driver, 'distance': best_distance},
        'avg_fuel_spend': avg_fuel,
        'best_vehicle': {'vehicle_plate': best_plate, 'total_cargo': best_cargo},
        'uniq_vehicle': uniq_plates,
        'number_of_uniq_vehicle': len(uniq_plates)
    }

    save_json('result.json', answers)

if __name__ == '__main__':
    main('V_9_data.json')
