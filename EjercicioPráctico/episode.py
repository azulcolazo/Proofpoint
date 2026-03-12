from abc import ABC

class Episode(ABC):
    # constructor
    def __init__(self, series_name, season_num, episode_num, episode_title, air_date) -> None:
        self.series_name = series_name
        self.season_num = season_num
        self.episode_num = episode_num
        self.episode_title = episode_title
        self.air_date = air_date

    # comparación de igualdad entre objetos Episode
    def __eq__(self, other):

        if not isinstance(other, Episode):
            return False

        if (
            self.series_name == other.series_name and
            self.season_num == other.season_num and
            self.episode_num == other.episode_num
        ):
            return True
        
        elif (
                self.series_name == other.series_name and
                self.season_num == 0 and other.season_num == 0 and
                self.episode_num == other.episode_num and
                self.episode_title == other.episode_title
        ):
            return True
        elif (
                self.series_name == other.series_name and
                self.episode_num == 0 and other.episode_num == 0 and
                self.season_num == other.season_num and
                self.episode_title == other.episode_title
        ):
            return True
        else:
            return False
        
    