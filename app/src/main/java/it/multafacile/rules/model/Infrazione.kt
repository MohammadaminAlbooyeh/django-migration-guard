package it.multafacile.rules.model

enum class Infrazione(
    val codiceArticolo: String,
    val descrizione: String,
    val importoMinimo: Double,
    val importoMassimo: Double,
    val puntiDecurtati: Int,
    val sospensionePatenteGiorni: IntRange? = null
) {
    SOSTA_VIETATA("Art. 157", "Sosta vietata", 42.0, 173.0, 0),
    DIVIETO_FERMATA("Art. 158", "Divieto di fermata", 42.0, 173.0, 0),
    MANCATA_PRECEDENZA("Art. 145", "Mancata precedenza", 173.0, 694.0, 2),
    SEMAFORO_ROSSO("Art. 146", "Attraversamento con semaforo rosso", 173.0, 694.0, 6),
    CINTURA_NON_INDOSSATA("Art. 172", "Mancato uso delle cinture di sicurezza", 83.0, 332.0, 5),
    USO_CELLULARE("Art. 173", "Uso del cellulare alla guida", 250.0, 1000.0, 5, 7..30),
    GUIDA_SENZA_PATENTE("Art. 116", "Guida senza patente", 5100.0, 25822.0, 0),
    SORPASSO_VIETATO("Art. 148", "Sorpasso vietato", 173.0, 694.0, 4),
    DISTANZA_SICUREZZA("Art. 149", "Mancato rispetto delle distanze di sicurezza", 87.0, 344.0, 4),
    CONTROMANO("Art. 143", "Circolazione contromano", 173.0, 694.0, 4)
}
