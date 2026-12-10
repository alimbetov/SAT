package kz.knowledgeacademy.bank;

import java.util.Locale;

final class AnswerComparator {
    private AnswerComparator() {}
    static String norm(String value) {
        return value.strip().toLowerCase(Locale.ROOT).replaceAll("(?U)\\s+", "")
            .replace('−','-').replace("π","pi").replace(',','.').replace("²","^2").replace("³","^3");
    }
    static double numeric(String value) {
        try {
            if (value.matches("[+-]?\\d+(?:\\.\\d+)?")) return Double.parseDouble(value);
            if (value.matches("[+-]?\\d+/[+-]?\\d+")) {
                String[] parts=value.split("/");
                double denominator=Double.parseDouble(parts[1]);
                return denominator==0?Double.NaN:Double.parseDouble(parts[0])/denominator;
            }
        } catch (NumberFormatException ignored) {}
        return Double.NaN;
    }
    static boolean equivalent(String actual,String expected) {
        String a=norm(actual), b=norm(expected);
        if (a.equals(b)) return true;
        double x=numeric(a), y=numeric(b);
        return Double.isFinite(x)&&Double.isFinite(y)&&Math.abs(x-y)<=1e-10*Math.max(1,Math.abs(y));
    }
}
