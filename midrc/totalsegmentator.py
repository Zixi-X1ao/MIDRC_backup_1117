import matplotlib as mpl
import numpy as np


def cmap(labels):
    cycle = mpl.rcParams['axes.prop_cycle'].by_key()['color']
    bg = mpl.colors.to_rgba((0, 0, 0, 0))
    fg = [mpl.colors.to_rgba(cycle[((x - 1) % len(cycle[1:])) + 1]) for x in np.unique(labels)]
    return mpl.colors.ListedColormap([bg] + fg)


def segment(fnii, task='total', quiet=True, **kwargs):
    from totalsegmentator.map_to_binary import class_map
    from totalsegmentator.python_api import totalsegmentator
    img = totalsegmentator(fnii, task=task, quiet=quiet, **kwargs)
    image = np.transpose(img.dataobj[:], (2,1,0))
    legend = class_map[task]
    return image, legend
