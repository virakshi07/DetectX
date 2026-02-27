def route_department(severity):
    if severity is None:
        return "general"

    if severity >= 0.8:
        return "emergency_road"

    if severity >= 0.5:
        return "road_maintenance"

    return "local_ward"