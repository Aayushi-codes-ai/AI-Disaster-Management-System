from abc import ABC, abstractmethod
from pydantic import BaseModel, ConfigDict, Field


class RouteData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    origin_latitude: float
    origin_longitude: float
    destination_latitude: float
    destination_longitude: float
    distance_km: float
    estimated_minutes: float
    route_status: str = Field(..., description="Route status: OPEN, SLOW, BLOCKED, UNSAFE")
    blocked_roads: list[str] = Field(default_factory=list)


class RouteService(ABC):
    @abstractmethod
    def get_route(
        self,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float,
    ) -> RouteData:
        raise NotImplementedError


class MockRouteService(RouteService):
    def get_route(
        self,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float,
    ) -> RouteData:
        dist = abs(dest_lat - origin_lat) + abs(dest_lon - origin_lon)

        if dist > 1.0:
            return RouteData(
                origin_latitude=origin_lat,
                origin_longitude=origin_lon,
                destination_latitude=dest_lat,
                destination_longitude=dest_lon,
                distance_km=round(dist * 111.0, 2),
                estimated_minutes=round(dist * 111.0 * 2.5, 1),
                route_status="BLOCKED",
                blocked_roads=["Main Highway Bridge", "Sector 4 Underpass"],
            )
        else:
            return RouteData(
                origin_latitude=origin_lat,
                origin_longitude=origin_lon,
                destination_latitude=dest_lat,
                destination_longitude=dest_lon,
                distance_km=round(dist * 111.0, 2),
                estimated_minutes=round(dist * 111.0 * 1.5, 1),
                route_status="OPEN",
                blocked_roads=[],
            )