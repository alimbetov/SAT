package kz.knowledgeacademy;

import java.time.*;
import java.util.*;
import kz.knowledgeacademy.learning.LearningProgress;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class LearningProgressTest {
    private final Instant start=Instant.parse("2026-01-01T00:00:00Z");
    private LearningProgress.Event e(String id,long hours,boolean correct,boolean first,Integer help){
        return new LearningProgress.Event("fm",id,1,correct,first,help,start.plus(Duration.ofHours(hours)));
    }
    @Test void intervalsAndEarlyRepeat(){
        var events=new ArrayList<>(List.of(e("A",0,true,true,0),e("A",12,true,false,0)));
        var titles=Map.of("fm","Math");var now=start.plus(Duration.ofDays(10));
        assertEquals(start.plus(Duration.ofDays(1)),LearningProgress.schedule(events,titles,now).getFirst().due());
        events.add(e("A",24,true,false,0));
        assertEquals(start.plus(Duration.ofDays(4)),LearningProgress.schedule(events,titles,now).getFirst().due());
        events.add(e("A",96,true,false,0));
        assertEquals(start.plus(Duration.ofDays(11)),LearningProgress.schedule(events,titles,now).getFirst().due());
        events.add(e("A",120,true,false,2));
        assertEquals(start.plus(Duration.ofDays(6)),LearningProgress.schedule(events,titles,now).getFirst().due());
        events.add(e("B",0,true,true,null));
        assertEquals(1,LearningProgress.schedule(events,titles,now).size());
    }
    @Test void xpRecoveryAndDailyDistinctCount(){
        var events=List.of(e("A",0,true,true,0),e("A",1,true,false,0),e("B",2,false,true,0),e("B",3,true,false,2),e("B",4,true,false,0),e("C",20,false,true,0));
        var r=LearningProgress.rewards(events,start.plus(Duration.ofHours(5)),5);
        assertEquals(15,r.xp());assertEquals(1,r.firstCorrect());assertEquals(1,r.recovered());assertEquals(2,r.today());assertTrue(r.recoveryBadge());assertFalse(r.missionComplete());
        assertEquals(1,LearningProgress.rewards(events,start.plus(Duration.ofHours(21)),5).today());
    }
}
