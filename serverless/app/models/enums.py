import enum


class DelivTempType(enum.IntEnum):
    FROZEN = 1
    CHILLED = 2
    NORMAL = 9


class DiscType(enum.IntEnum):
    # disc_type	1：値下げ、2：くらし応援最安値、3：特別価格、4：期間連続特価（特別価格）、 5：コープ特価（特別価格）
    PRICE_DOWN = 1
    LOWEST_PRICE = 2
    SPECIAL_PRICE = 3
    CONTINUOUS_SPECIAL_PRICE = 4
    COOP_SPECIAL_PRICE = 5


class PlanningPhaseType(enum.IntEnum):
    # plan_phase_type	1：新（季節毎）、2：終、3：リニューアル、4：今季初、5：今季最終、6：今回限り
    NEW = 1
    END = 2
    RENEWAL = 3
    FIRST_OF_SEASON = 4
    LAST_OF_SEASON = 5
    ONE_TIME_ONLY = 6


class VolumeBonusType(enum.IntEnum):
    # volume_bonus_type	0：なし　1：増量セール　2：徳用マーク
    NONE = 0
    SALE = 1
    BULK = 2


class NextPlanningType(enum.IntEnum):
    # next_planning_type	1：翌週、2：翌々週　3：未定　4：企画指定, 次回予定サイクル、青果次回予定のどちらかを設定
    NEXT_WEEK = 1
    WEEK_AFTER_NEXT = 2
    UNDECIDED = 3
    PLANNING_SPECIFIED = 4


class DelivPlanningType(enum.IntEnum):
    # deliv_planning_type	1：翌週　2：翌々週　3：３週後　4：４週以降
    NEXT_WEEK = 1
    WEEK_AFTER_NEXT = 2
    THREE_WEEKS_LATER = 3
    FOUR_WEEKS_OR_LATER = 4
