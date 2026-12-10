package kz.knowledgeacademy;

import java.util.List;
import kz.knowledgeacademy.learning.KnowledgeGalaxy;
import kz.knowledgeacademy.learning.MasteryService;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class KnowledgeGalaxyTest {
    private KnowledgeGalaxy.Node node(String skill,int total,int attempted,int independent,int correct){
        return new KnowledgeGalaxy.Node("fm",skill,skill,"reason",total,1,new MasteryService.Evidence(attempted,independent,correct,attempted-independent,0));
    }
    @Test void recommendationUsesEvidenceNotViewsOrLocks(){
        var weak=node("fractions",8,3,3,1);
        var fresh=node("equations",4,0,0,0);
        assertEquals(weak,KnowledgeGalaxy.next(List.of(weak,fresh)));
        var progress=node("fractions",8,4,4,4);
        assertEquals(fresh,KnowledgeGalaxy.next(List.of(progress,fresh)));
        var small=node("fractions",1,1,1,1);
        assertEquals(fresh,KnowledgeGalaxy.next(List.of(small,fresh)));
        assertEquals(small,KnowledgeGalaxy.next(List.of(small)));
        assertNull(KnowledgeGalaxy.next(List.of(progress)));
    }
    @Test void routeInventory(){
        assertEquals(15,KnowledgeGalaxy.specs().size());
        assertEquals(60,KnowledgeGalaxy.specs().stream().flatMap(r->r.nodes().stream()).map(KnowledgeGalaxy.NodeSpec::key).distinct().count());
    }
}
