"""
Extension that contains shortcuts, that go beyond the core functionality.
Some signature complexities exceed beginner level and are meant for more advanced use cases.
This extension is not held to the same rigorous standards as the core library.
It may introduce breaking changes even in minor updates.
"""

import queue
import threading
import time
import traceback
from typing import Callable
from typing import Literal

from st_minecraft.core import NoDataError
from st_minecraft.core import connect
from st_minecraft.en import Material
from st_minecraft.en import MaterialCollection
from st_minecraft.en import Player
from st_minecraft.en import boss_bar
from st_minecraft.en import get_all_player_names
from st_minecraft.en import get_all_players
from st_minecraft.en import get_block
from st_minecraft.en import send_to_chat
from st_minecraft.en import set_block
from st_minecraft.en import wait


def get_block_below_player(player: Player, y_level: int = -1) -> Material:
    """
    Get the block below the player by simply passing the player

    Args:
        player: the player to use
        y_level: y-level offset of player (-1 -> block directly under player, -10 -> 10 block below)
    """
    return get_block(player.x, player.y + y_level, player.z)


def set_block_below_player(player: Player, material: MaterialCollection, at: int = -1) -> None:
    """
    Set a block below a player

    Args:
        player: the player to use
        material: the material to use
        at: y-level offset of player (-1 -> block directly under player, -10 -> 10 block below)
    """
    set_block(player.x, player.y + at, player.z, material)


def plattform_below_player(player: Player, radius: int, material: MaterialCollection, y_level: int = -1):
    """
    Set an N x N platform below a player

    Args:
        player: the player to use
        radius: radius around player with player in center (1 -> 3x3, 2 -> 5x5)
        material: the material to use
        y_level: y-level offset of player (-1 -> block directly under player, -10 -> 10 block below)
    """
    for x in range(-radius, radius + 1):
        for z in range(-radius, radius + 1):
            set_block(player.x + x, y_level, player.z + z, material)


def countdown(seconds: int = 10, send_in_chat: bool = True):
    """
    Do a countdown. This function returns when countdown has finished

    Args:
        seconds: seconds to wait
        send_in_chat: if True (default) the countdown will be sent to chat

    Returns:

    """
    for i in range(seconds, 0, -1):
        if send_in_chat:
            send_to_chat(f"{i}")
        wait(1)


def countdown_boss_bar(
    seconds: float,
    bar: boss_bar.BossBar,
    run_down: Literal["down", "up"] = "down",
    delete_on_end: bool = True,
    do_in_each_step: Callable = lambda: None,
    time_step_size: float = 0.1,
) -> boss_bar.BossBar:
    """
    Display time progress via boss-bar and optionally execute a task each time step.
    Args:
        seconds: seconds to countdown (allows for float, e.g. 1.5)
        bar: the boss-bar to do the countdown with
        run_down: decide if bar shall run down or fill (default is "down")
        delete_on_end: whether the boss-bar shall be deleted when countdown reached 0 (default: True)
        do_in_each_step: a function to be called each time step
        time_step_size: step size of the countdown (default: 0.1)

    Returns: remaining state of the boss-bar passed to the function (remember: if delete_on_end the bar is deleted)
    """

    # run down case
    if run_down:
        bar = boss_bar.set_value(bar, 1)
    # run up case
    else:
        bar = boss_bar.set_value(bar, 0)

    remaining_time = seconds
    step_size = 1 / (seconds * 10)
    while remaining_time > 0:
        do_in_each_step()

        if run_down:
            wert = bar.value - step_size
        else:
            wert = bar.value + step_size

        # run down case
        if wert < 0:
            wert = 0
        # run up case
        elif wert > 1:
            wert = 1

        bar = boss_bar.set_value(bar, wert)
        wait(0.1)
        remaining_time = remaining_time - time_step_size

    if delete_on_end:
        boss_bar.delete_bar(bar)

    return bar


def start_for_all_players(
    game: Callable[[Player, int], None],
    on_thread_death: Literal["exit_program", "stop_thread", "restart_thread"] = "restart_thread",
    restart_delay: float = 1,
    start_for_new_players: bool = True,
    check_interval: float = 1,
) -> None:
    """
    Run a function once per online player, each in its own (daemon) thread.
    The main thread keeps track of all player threads and regularly checks for players that joined later.
    Blocks until all threads have finished, or forever if start_for_new_players is True. [AI generated]

    Args:
        game: function to run per player, called as game(player, player_index)
        on_thread_death: what to do when the function raises an exception
            "exit_program": re-raise the exception in the main thread, which ends the program
            "stop_thread": print the error and end only this player's thread (default)
            "restart_thread": print the error and restart the function for this player after restart_delay seconds.
                If the player is no longer online, the thread ends instead.
        restart_delay: seconds to wait before restarting a thread (default: 1)
        start_for_new_players: start a thread for each player that joins later, also for players that rejoin after
            their thread ended (default: True)
        check_interval: seconds between two checks for new players (default: 1)
    """
    fatal_errors: queue.Queue[Exception] = queue.Queue()

    def run(player_name: str) -> None:
        """Run the game for one player and handle its death according to on_thread_death."""
        while True:
            # fetch a fresh snapshot, the index may have shifted since the last (re)start
            try:
                players = get_all_players()
            except NoDataError:
                players = []
            index = next((i for i, p in enumerate(players) if p.name == player_name), None)
            if index is None:
                print(f"[{player_name}] player is not online anymore, ending thread")
                return

            try:
                game(players[index], index)
                return
            except Exception as e:
                if on_thread_death == "exit_program":
                    fatal_errors.put(e)
                    return
                print(f"[{player_name}] thread died:")
                traceback.print_exc()
                if on_thread_death == "stop_thread":
                    return
                print(f"[{player_name}] restarting thread in {restart_delay} seconds")
                wait(restart_delay)

    # one thread per player name, an entry is kept as long as the player is online,
    #  so a stopped thread is not restarted by the check for new players
    threads: dict[str, threading.Thread] = {}

    def start_threads_for_new_players() -> None:
        """Start a thread for each online player without one and forget players that left after their thread ended."""
        online = set(get_all_player_names())
        for name in [n for n, t in threads.items() if n not in online and not t.is_alive()]:
            del threads[name]
        for name in online - threads.keys():
            print(f"[{name}] starting thread")
            threads[name] = threading.Thread(target=run, args=(name,), name=name, daemon=True)
            threads[name].start()

    start_threads_for_new_players()
    if not threads:
        print("no players online, nothing to start yet")

    # wait on the error queue instead of join(), so errors are re-raised immediately and Ctrl+C works
    while start_for_new_players or any(t.is_alive() for t in threads.values()):
        try:
            raise fatal_errors.get(timeout=check_interval)
        except queue.Empty:
            pass
        if start_for_new_players:
            start_threads_for_new_players()
    # a thread may have reported its error right before the loop condition was checked
    if not fatal_errors.empty():
        raise fatal_errors.get_nowait()


if __name__ == "__main__":
    connect()

    b = boss_bar.create_bar("test", "test")
    countdown_boss_bar(2.33, b, run_down="down", delete_on_end=False)
    countdown_boss_bar(1.33, b, run_down="up", do_in_each_step=lambda: print(time.time()))
