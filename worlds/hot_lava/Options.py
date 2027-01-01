from __future__ import annotations

from dataclasses import dataclass
from typing import Final, TYPE_CHECKING
from Options import OptionError, DefaultOnToggle, PerGameCommonOptions, TextChoice, Toggle, Range, Choice, OptionList, DeathLink
from .Data import game_world_dict

if TYPE_CHECKING:
    from .World import HotLavaWorld
    
all_worlds: Final[tuple[str, ...]] = (
    "gym_class",
    "playground",
    "school",
    "wholesale",
    "master_class",
    "basement",
    "roccos_arcade",
)
    
default_worlds: Final[tuple[str, ...]] = (
    "gym_class",
    "playground",
    "school",
    "wholesale",
    "master_class",
    "basement",
    "roccos_arcade",
)
    
class EnabledWorlds(OptionList):
    """
    The list of worlds that are enabled for checks in-game.
    Your Start World and Goal World are always enabled, so at least 2 worlds will be enabled.
    
    Valid options: gym_class, playground, school, wholesale, master_class, basement, roccos_arcade
    """
    
    display_name = "Enabled Worlds"
    valid_keys = all_worlds
    default = default_worlds
    
    value: list[str]
    
class WorldSelect(Choice):
    """
    Select a world from the list of worlds
    """
    
    option_random_world = 0
    option_gym_class = 1
    option_playground = 2
    option_school = 3
    option_wholesale = 4
    option_master_class = 5
    option_basement = 6
    option_roccos_arcade = 7
    
class StartWorld(WorldSelect):
    """
    The world that you will have unlocked at the start. Must be different from Goal World.
    If this world is not in your list of enabled worlds, it will automatically be added.
    random_world picks one of your enabled worlds.
    """
    
    display_name = "Start World"
    
    default = WorldSelect.option_gym_class
    
class GoalWorld(WorldSelect):
    """
    The world you must complete to finish your game. Must be different from Start World.
    If this world is not in your list of enabled worlds, it will automatically be added.
    random_world picks one of your enabled worlds.
    """

    display_name = "Goal World"

    default = WorldSelect.option_master_class

class EnableTimeStars(Toggle):
    """
    Whether stars for completing a course within a certain amount of time will be enabled as checks
    """
    display_name = "Enable Time Stars"

class EnableNoDeathsStars(Toggle):
    """
    Whether stars for completing a course without dying will be enabled as checks
    """
    display_name = "Enable No Deaths Stars"
    
class EnableCollectibleStars(Toggle):
    """
    Whether stars for picking up course collectibles (Golden Pins, G.A.T. Comics, etc.) will be enabled as checks
    """
    display_name = "Enable Collectible Stars"
    
class EnableChallengeStars(Toggle):
    """
    Whether stars for completing course-specific challenges (No Swinging, Reach a Target Speed, etc.) will be enabled as checks
    """
    display_name = "Enable Challenge Stars"
    
class EnablePogoStars(DefaultOnToggle):
    """
    Whether stars for completing Pogo trials will be enabled as checks
    """
    display_name = "Enable Pogo Stars"

class EnableTinyToyStars(DefaultOnToggle):
    """
    Whether stars for completing Tiny Toy trials will be enabled as checks
    """
    display_name = "Enable Tiny Toy Stars"

class EnableJetpackStars(DefaultOnToggle):
    """
    Whether stars for completing Jetpack trials will be enabled as checks
    """
    display_name = "Enable Jetpack Stars"
    
class EnableChaseTheGradeStars(DefaultOnToggle):
    """
    Whether stars for completing Chase the Grade trials will be enabled as checks
    """
    display_name = "Enable Chase the Grade Stars"

class EnableAllCourseStars(Toggle):
    """
    Whether stars for completing All Course Marathon will be enabled as checks
    """
    display_name = "Enable All Course Stars"

class EnableBuddyStars(Toggle):
    """
    Whether stars for completing courses (except chase courses) with Buddy will be enabled as checks
    """
    display_name = "Enable Buddy Stars"

class EnableBuddyChaseStars(DefaultOnToggle):
    """
    Whether stars for completing chase courses with Buddy will be enabled as checks
    """
    display_name = "Enable Buddy Chase Stars"
    
class DeathLinkAmnesty(Range):
    """
    How many deaths it takes to send a DeathLink. Only used when DeathLink is enabled.
    1 sends a DeathLink on every death.
    """
    display_name = "DeathLink Amnesty"
    range_start = 1
    range_end = 50
    default = 5

class TrapFillPercentage(Range):
    """
    The percentage of filler items in the pool to replace with traps
    """
    display_name = "Trap Fill Percentage"
    range_start = 0
    range_end = 100
    default = 0

@dataclass
class HotLavaOptions(PerGameCommonOptions):
    enabled_worlds: EnabledWorlds
    start_world: StartWorld
    goal_world: GoalWorld
    
    enable_time_stars: EnableTimeStars
    enable_no_deaths_stars: EnableNoDeathsStars
    enable_collectible_stars: EnableCollectibleStars
    enable_challenge_stars: EnableChallengeStars
    enable_pogo_stars: EnablePogoStars
    enable_tiny_toy_stars: EnableTinyToyStars
    enable_jetpack_stars: EnableJetpackStars
    enable_chase_the_grade_stars: EnableChaseTheGradeStars
    enable_all_course_stars: EnableAllCourseStars
    enable_buddy_stars: EnableBuddyStars
    enable_buddy_chase_stars: EnableBuddyChaseStars
    
    death_link: DeathLink
    death_link_amnesty: DeathLinkAmnesty
    trap_fill_percentage: TrapFillPercentage
    
    
option_id_to_world_name: dict[int, str] = {
    WorldSelect.option_random_world: "Random",
    WorldSelect.option_gym_class: "Gym Class",
    WorldSelect.option_playground: "Playground",
    WorldSelect.option_school: "School",
    WorldSelect.option_wholesale: "Wholesale",
    WorldSelect.option_master_class: "Master Class",
    WorldSelect.option_basement: "Basement",
    WorldSelect.option_roccos_arcade: "Rocco's Arcade",
}

def get_enabled_world_names(world: HotLavaWorld) -> list[str]:
    enabled_worlds: list[str] = []
    unique_worlds = list(dict.fromkeys(world.options.enabled_worlds.value))
    
    for camel_case_name in unique_worlds:
        game_world_name = next((key for key, value in game_world_dict.items() if value.camel_case_name == camel_case_name), None)
        enabled_worlds.append(game_world_name)

    return enabled_worlds

def get_world_name(world_key: str) -> str:
    """Converts an option key (e.g. "master_class") to its game world name (e.g. "Master Class")"""
    return next(key for key, value in game_world_dict.items() if value.camel_case_name == world_key)

def resolve_world_option(world: HotLavaWorld, option: WorldSelect, exclude: str | None = None) -> str:
    """
    Resolves random_world to a concrete world (never `exclude`) and adds the world to enabled worlds.
    Returns the option key, e.g. "master_class".
    """
    enabled_keys = world.options.enabled_worlds.value

    if option.value == WorldSelect.option_random_world:
        # pick from the enabled worlds, or from every world if no other world is enabled
        candidates = [key for key in dict.fromkeys(enabled_keys) if key != exclude] or [key for key in all_worlds if key != exclude]
        option.value = option.options[world.random.choice(candidates)]

    world_key = option.current_key
    if world_key not in enabled_keys:
        enabled_keys.append(world_key)

    return world_key

def resolve_start_and_goal_worlds(world: HotLavaWorld) -> tuple[str, str]:
    """
    Resolves the start and goal worlds so that they are different and both enabled,
    which also guarantees at least 2 enabled worlds.
    Returns the game world names (start, goal), e.g. ("Gym Class", "Master Class").
    """
    start_option = world.options.start_world
    goal_option = world.options.goal_world

    if start_option.value != WorldSelect.option_random_world and start_option.value == goal_option.value:
        raise OptionError(f"Hot Lava: Player {world.player_name} has the same Start World and Goal World "
                          f"({start_option.current_key}). They must be different.")

    # resolve a fixed choice before a random one, so the random pick can avoid it
    if start_option.value == WorldSelect.option_random_world and goal_option.value != WorldSelect.option_random_world:
        goal_key = resolve_world_option(world, goal_option)
        start_key = resolve_world_option(world, start_option, exclude=goal_key)
    else:
        start_key = resolve_world_option(world, start_option)
        goal_key = resolve_world_option(world, goal_option, exclude=start_key)

    return get_world_name(start_key), get_world_name(goal_key)
