"""Public site content. Import this package after `src/` is on sys.path."""

from .hands import COURSES as HANDS_COURSES
from .hands import PROJECT as HANDS
from .huanshi import COURSE as HUANSHI_COURSE
from .huanshi import PROJECT as HUANSHI
from .sentinel import COURSE as SENTINEL_COURSE
from .sentinel import PROJECT as SENTINEL
from .sroi import COURSE as SROI_COURSE
from .tiaodeng import COURSE as TIAODENG_COURSE
from .tiaodeng import PROJECT as TIAODENG
from .yichuang import COURSE as YICHUANG_COURSE
from .yichuang import PROJECT as YICHUANG
from .workshops import WORKSHOPS
from .zhiyuan import COURSE as ZHIYUAN_COURSE
from .zhiyuan import PROJECT as ZHIYUAN

PROJECTS = [YICHUANG, SENTINEL, ZHIYUAN, TIAODENG, HANDS, HUANSHI]

COURSES = [
    YICHUANG_COURSE,
    SENTINEL_COURSE,
    ZHIYUAN_COURSE,
    SROI_COURSE,
    TIAODENG_COURSE,
    *HANDS_COURSES,
    HUANSHI_COURSE,
]

for item in COURSES:
    item["workshop"] = WORKSHOPS[item["id"]]

FEATURED_IDS = ["yichuang", "sentinel", "zhiyuan", "huanshi"]
