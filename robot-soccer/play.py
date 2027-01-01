import numpy as np
from dm_control import viewer
from dm_control.locomotion import soccer

env = soccer.load(team_size=2, time_limit=30.0, walker_type=soccer.WalkerType.BOXHEAD)
specs = env.action_spec()

def random_players(timestep):
    return [np.random.uniform(s.minimum, s.maximum, s.shape) for s in specs]

viewer.launch(env, policy=random_players)
