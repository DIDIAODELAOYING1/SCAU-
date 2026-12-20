from flight import P,O,Shot
from flight_title import Captions
class Cover(Captions):
    def draw(self,program,t,unit):
        super().draw(program,1.,unit)
if __name__=='__main__':
    shot=Shot(2560,1440)
    shot.title=Cover(shot.ctx,shot.W,shot.H)
    shot.sample(14.96,16).save(O/'五山校园沙盘-视频封面.jpg',quality=96,subsampling=0)
