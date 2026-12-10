package kz.knowledgeacademy.learning;

import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class RecallDraftStore {
    private final JdbcTemplate jdbc;
    public RecallDraftStore(JdbcTemplate jdbc){this.jdbc=jdbc;}
    public record Entry(String questionId,String locale,UUID parent,String bank,int number) {}
    public Optional<String> find(UUID owner,String question,String locale){
        return jdbc.query("SELECT draft FROM recall_draft WHERE learner_id=? AND question_id=? AND locale=?",
            (rs,n)->rs.getString(1),owner,question,locale).stream().findFirst();
    }
    public List<Entry> list(UUID owner){
        return jdbc.query("""
            SELECT d.question_id,d.locale,d.parent_attempt_id,a.bank_id,a.question_number
            FROM recall_draft d JOIN learning_attempt a ON a.id=d.parent_attempt_id
            AND a.learner_id=d.learner_id AND a.question_id=d.question_id
            WHERE d.learner_id=? ORDER BY d.updated_at DESC,d.question_id,d.locale LIMIT 100
            """,(rs,n)->new Entry(rs.getString(1),rs.getString(2),rs.getObject(3,UUID.class),rs.getString(4),rs.getInt(5)),owner);
    }
    public void save(UUID owner,String question,String locale,UUID parent,String draft){
        int rows=jdbc.update("""
            INSERT INTO recall_draft (learner_id,question_id,locale,parent_attempt_id,draft)
            SELECT learner_id,question_id,?,id,? FROM learning_attempt
            WHERE id=? AND learner_id=? AND question_id=?
            ON CONFLICT (learner_id,question_id,locale) DO UPDATE
            SET parent_attempt_id=excluded.parent_attempt_id,draft=excluded.draft,updated_at=now()
            """,locale,draft,parent,owner,question);
        if(rows!=1)throw new IllegalStateException("Recall parent unavailable");
    }
    public void delete(UUID owner,String question,String locale){
        jdbc.update("DELETE FROM recall_draft WHERE learner_id=? AND question_id=? AND locale=?",owner,question,locale);
    }
}
