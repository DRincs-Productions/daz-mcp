"""Stdio MCP entry point. Existing upstream remains available alongside this server."""
from fastmcp import FastMCP
from .scene import SceneService
from .camera import CameraService
from .spatial import SpatialService
from .tracking import TrackingService

mcp = FastMCP('drincs-daz-mcp')


@mcp.tool()
def scene_inventory(offset: int = 0, limit: int = 50) -> dict:
    """Read a bounded page of scene nodes and IDs."""
    return SceneService().inventory(offset, limit)


@mcp.tool()
def scene_batch(groups: list[list[dict]]) -> dict:
    """Apply independent groups of static numeric edits; compensate failed groups."""
    return SceneService().batch(groups)


@mcp.tool()
def camera_snapshot(node_id: int) -> dict:
    """Capture six local camera channels and focal length in mm."""
    return CameraService().snapshot(node_id)


@mcp.tool()
def camera_restore(state: dict) -> dict:
    """Restore a captured camera state and verify readback."""
    return CameraService().restore(state)


def main():
    mcp.run()


@mcp.tool()
def spatial_measure(node_id: int) -> dict:
    """Read world pivot and axis-aligned bounds in DAZ centimeters."""
    return SpatialService().measure(node_id)


@mcp.tool()
def spatial_relation(first_id: int, second_id: int) -> dict:
    """Broad-phase separation/overlap; does not certify mesh collisions."""
    service = SpatialService()
    return service.relation(service.measure(first_id), service.measure(second_id))


@mcp.tool()
def scene_snapshot() -> dict:
    """Read transform/hierarchy state for tracking; excludes materials and morphs."""
    return TrackingService().snapshot()


@mcp.tool()
def scene_changes(before: dict) -> dict:
    """Compare a snapshot with current live state and return compact changes."""
    service = TrackingService()
    return service.compare(before, service.snapshot())
