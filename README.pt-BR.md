# Inventários de biodiversidade no Brasil

English version: [README.md](README.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23680348.svg)](https://doi.org/10.5281/zenodo.23680348)

8.983 ocorrências de espécies em 839 eventos de amostragem, tiradas das tabelas de espécies de 48 publicações brasileiras de acesso aberto, de 1982 a 2025: peixes, aves, mamíferos, morcegos, anfíbios e répteis, insetos, carrapatos, árvores, herbáceas, plantas aquáticas e de manguezal e macroalgas, da Amazônia, do Cerrado, da Caatinga, do Pantanal, da Mata Atlântica, do Pampa e do litoral, em 21 estados e no Distrito Federal. Cada linha é um táxon num evento exatamente como foi impresso, em termos Darwin Core, com a página e a tabela de onde saiu.

**Vai somar contagens? Use só as linhas com `count_role` = `primary`.** O mesmo levantamento costuma sair impresso em mais de uma tabela, e 2.301 linhas repetem uma observação que outra linha já traz.

Essas listas foram impressas como folhetos da Embrapa, artigos de periódico e dissertações e teses, e os registros delas não estão no GBIF. Cada documento foi conferido no GBIF antes de ser transcrito, e nenhum dos 48 tinha os registros desse levantamento lá. Este dataset torna essas listas pesquisáveis e combináveis com outros dados de ocorrência.

Faz parte do [Paper Rerun](https://paper-rerun.github.io), na linha Open Tables. O trabalho foi feito por agentes de IA num computador doméstico e revisado por uma pessoa antes da publicação.

## Versões

- **v3.0.0** (dezembro de 2026): 48 documentos. Junta uma terceira rodada de 20 documentos (6.133 ocorrências) e marca as repetições nos 48 (`count_role`, `repeats_occurrenceID`, `repeat_kind`, `repeat_note`). Traz coordenada decimal derivada da impressa, lê mais formatos de data e leva pro CSV o cabeçalho da coluna de onde o valor saiu. Os `occurrenceID` da v2.0.0 não mudaram. Nas linhas antigas, 595 mudaram `eventDate`, 5 ausências passaram de PreservedSpecimen para HumanObservation, 3 ganharam `code_meaning` e 197 eventos ganharam coordenada decimal.
- **v2.0.0** (novembro de 2026): 28 documentos. Junta uma rodada de 20 documentos aos 8 do piloto, todos fundidos com o schema 2.0. O schema novo traz `eventDate` em ISO derivado da data impressa, tira o `basisOfRecord` do que cada documento imprime sobre o destino do material e marca em `name_status` os nomes que a impressão deixa incompletos.
- **v1.0.0** (outubro de 2026): piloto de 8 publicações da Embrapa, 1.152 ocorrências.

## O que tem

| | |
|---|---|
| Publicações | 48: 28 dos repositórios abertos da Embrapa (Alice e Infoteca-e) e 20 dos repositórios de 15 universidades, quase todas dissertações e teses; 1982 a 2025 |
| Eventos | 839 (48 estudos, 145 sítios, 99 sítio-campanhas, 142 campanhas, 235 pontos, 23 parcelas, 42 unidades de habitat, 47 estratos e 58 métodos), em AC, AM, AP, BA, DF, GO, MA, MG, MS, MT, PA, PB, PE, PI, PR, RJ, RN, RO, RS, SC, SP e TO |
| Ocorrências | 8.983 (7.661 presenças e 1.322 ausências impressas; 7.584 HumanObservation, 1.398 PreservedSpecimen e 1 MachineObservation), 2.621 nomes distintos como impressos |
| Repetições | 6.682 linhas principais e 2.301 repetições, em 30 documentos |

| Documento | Grupo | Bioma, UF | Ano | Eventos | Ocorrências | Repetições |
|---|---|---|---:|---:|---:|---:|
| freydargas2014 | peixes | Pantanal, MS | 2014 | 21 | 138 | 0 |
| nunes2009 (aves) | aves | Pantanal, MS | 2009 | 5 | 189 | 0 |
| bianconi2004 | morcegos | Mata Atlântica, PR | 2004 | 8 | 56 | 0 |
| camargo2009 | mariposas Saturniidae | Cerrado, RO e GO | 2009 | 13 | 95 | 0 |
| miranda1982 | anfíbios e répteis | Caatinga, PE | 1982 | 13 | 161 | 26 |
| calixto2014 | árvores e arbustos | Caatinga, PE | 2014 | 3 | 106 | 52 |
| silva2009 | mamíferos e aves de caça | Amazônia, AC | 2009 | 32 | 231 | 22 |
| sandel2000 | árvores, palmeiras e sub-bosque | Amazônia, PA | 2000 | 10 | 176 | 0 |
| mai2010 | peixes de currais de pesca | litoral, PI | 2010 | 1 | 118 | 1 |
| queiroga2018 | peixes de vereda | Cerrado, MG | 2018 | 14 | 36 | 4 |
| winckler2011 | peixes em lavoura de arroz | Pampa, RS | 2011 | 7 | 12 | 0 |
| mauricio2018 | aves | Pampa, RS | 2018 | 4 | 193 | 2 |
| carvalho2013 | aves aquáticas | Cerrado, MG | 2013 | 58 | 192 | 51 |
| silva2009b | mamíferos e aves | Amazônia, AM | 2009 | 32 | 254 | 24 |
| dias2006 | mamíferos | Mata Atlântica, PR | 2006 | 3 | 50 | 1 |
| nunes2009 (mamíferos) | mamíferos | Mata Atlântica, MG | 2009 | 29 | 86 | 51 |
| silveira2010 | morcegos | Pantanal, MS | 2010 | 3 | 36 | 0 |
| gordo2003 | anuros | Pantanal, MS | 2003 | 1 | 19 | 0 |
| carosini2013 | anuros de serrapilheira | Mata Atlântica, MG | 2013 | 17 | 84 | 0 |
| santos2019 | besouros coprófagos | Amazônia, AC | 2019 | 1 | 15 | 0 |
| rodrigues2010 | besouros coprófagos | Pantanal, MS | 2010 | 5 | 35 | 2 |
| pereira2011 | borboletas | Cerrado, MG | 2011 | 1 | 27 | 0 |
| viana2020 | esfingídeos e saturnídeos | Cerrado, MG | 2020 | 16 | 130 | 0 |
| lopes2010 | abelhas e plantas visitadas | Cerrado-Caatinga, PI | 2010 | 15 | 172 | 42 |
| vieira2002 | árvores | Amazônia, RO | 2002 | 1 | 70 | 0 |
| tourinho1998 | manguezal e plantas associadas | litoral amazônico, PA | 1998 | 7 | 87 | 19 |
| pereira2012 | plantas lenhosas | Caatinga, PB | 2012 | 1 | 63 | 29 |
| rego2008 | abelhas sem ferrão e árvores de ninho | Cerrado, MA | 2008 | 1 | 19 | 0 |
| torresan2011 | aves de plantio de eucalipto | Cerrado, SP | 2011 | 2 | 54 | 0 |
| rosas2006 | mamíferos de médio e grande porte | Amazônia, AC | 2006 | 16 | 240 | 94 |
| silva2009 (escolitídeos) | besouros escolitídeos | Mata Atlântica, RJ | 2009 | 10 | 111 | 3 |
| cancado2008 | carrapatos e seus hospedeiros | Pantanal, MS | 2008 | 49 | 250 | 35 |
| queiroz2008 | árvores e palmeiras de várzea | Amazônia, AP | 2008 | 28 | 992 | 498 |
| silva2007 | morcegos | Caatinga, PE | 2007 | 58 | 1.202 | 592 |
| martins2007 | aves | Cerrado, GO e TO | 2007 | 73 | 924 | 85 |
| guerra2011 | gafanhotos | Cerrado, MT | 2011 | 5 | 135 | 2 |
| santos2009 | vespas sociais | Cerrado, BA | 2009 | 8 | 60 | 0 |
| reis2011 | peixes de igarapé | Amazônia-Cerrado, MA | 2011 | 21 | 202 | 17 |
| paula2012 | anuros | Cerrado, DF | 2012 | 39 | 456 | 228 |
| almeida2024 | peixes e invertebrados bentônicos | Amazônia, AM | 2024 | 13 | 154 | 25 |
| lirafilho2003 | lagartos | Mata Atlântica, PE | 2003 | 49 | 134 | 18 |
| nascimento2025 | libélulas | Amazônia-Cerrado, MA e TO | 2025 | 33 | 138 | 44 |
| viana2023 | abelhas das orquídeas | Cerrado, MG | 2023 | 72 | 217 | 120 |
| barbosa2023 | herbáceas e subarbustos | Caatinga, PB | 2023 | 3 | 125 | 45 |
| araujo2024 | borboletas | Amazônia, PA | 2024 | 1 | 35 | 0 |
| silva2006 | macroalgas marinhas | litoral, RN | 2006 | 16 | 337 | 53 |
| kafer2013 | macrófitas aquáticas | Pampa, RS | 2013 | 8 | 126 | 0 |
| braga2008 | peixes recifais | litoral, SC | 2008 | 13 | 241 | 116 |

Os dois nunes2009 e os três silva2009 são documentos diferentes, separados pelo `doc_id`.

Arquivos:
- `data/event.csv`: uma linha por evento de amostragem. Os eventos se encaixam por `parentEventID`, do estudo para baixo: sítio, campanha, ponto, parcela, unidade de habitat, estrato ou método. Um campo que o evento filho não imprime vem do evento acima mais próximo que imprime, e `inherited` diz de qual; coordenada impressa, esforço e tamanho de amostra nunca descem.
- `data/occurrence.csv`: uma linha por ocorrência, com `doc_id`, `page` e `table_or_figure`. O `eventID` aponta para a linha do evento a que ela pertence.
- `data/sources.csv`: as 48 publicações, com autores, link do registro, aviso de licença e a conferência no GBIF feita antes da transcrição.
- `qa/decisions.csv`: cada divergência entre as duas transcrições independentes e cada apontamento da conferência de contexto, e como foi resolvido conferindo o PDF (9.967 decisões, com a página).
- `qa/name_match.csv`: os nomes distintos, como impressos, conferidos no backbone do GBIF: 2.629 pares de nome e reino, 1.897 exatos, 204 aproximados, 520 só acima da espécie (280 deles impressos com "sp.", "aff.", "cf." ou "gr.") e 8 sem resultado. É conferência, não dado; o dataset não muda com ela.
- `qa/repeats_unsure.csv`: 46 grupos de linhas (149 ao todo) que podem ser a mesma observação, mas o documento não deixa claro. Nenhuma foi ligada à outra do grupo por causa dessa dúvida; 7 delas já são repetição de outra linha. O motivo vai junto.
- `method/`: o schema (`schema.json`, gerado por `build_schema.py`), os scripts de comparação, junção e conferência de nomes, a regra das repetições (`REPEATS.md`) e as checagens do schema e dos arquivos arbitrados.

### Colunas

Junte os dois arquivos de dados por `eventID`. O arquivo de eventos usa os termos Darwin Core `eventID`, `parentEventID`, `eventType`, `verbatimLocality`, `municipality`, `stateProvince`, `verbatimCoordinates`, `verbatimEventDate`, `eventDate`, `habitat`, `samplingProtocol`, `samplingEffort` e `recordedBy`. O de ocorrências usa `occurrenceID`, `eventID`, `basisOfRecord`, `eventDate`, `scientificName`, `identificationQualifier`, `family`, `order`, `vernacularName`, `occurrenceStatus`, `individualCount`, `organismQuantity` e `organismQuantityType`. As colunas que não têm termo no Darwin Core ficam com nomes nossos (`value_as_printed`, `printed_code`, `code_meaning`, `record_origin`, `name_status`, `material_fate`, `source_inconsistency` e outras) e estão descritas em `method/schema.json`, menos as que a junção cria: `code_meaning` é o significado do código na legenda, `column_header_as_printed` é o cabeçalho da coluna de onde o valor saiu, `column_header_meaning` é o significado desse cabeçalho, e as terminadas em `_source`, `_derivation` e `_eventID` dizem de onde saiu o valor derivado.

### Linhas repetidas

Um levantamento costuma sair em várias tabelas: a lista de espécies, a contagem por mês, as mesmas capturas divididas por sexo. Todas foram transcritas, então somar tudo conta o mesmo animal mais de uma vez. As contagens de `individualCount` somam 114.160 com as repetições e 86.764 sem elas.

- `count_role`: `primary` ou `repeat`. As principais trazem cada observação uma vez, até onde o documento deixa saber.
- `repeats_occurrenceID`: na repetição, as linhas principais que trazem a mesma observação, separadas por " | ".
- `repeat_kind`: `pooled` soma ou resume várias principais (876 linhas), `split` quebra uma principal em partes (814), `other_measure` traz a mesma observação em outra medida ou só como presença (450) e `same` é a mesma coisa impressa de novo (161).
- `repeat_note`: quando as duas impressões não batem ou não cobrem exatamente o mesmo.

Mesma espécie no mesmo lugar não basta: só é repetição quando os métodos, as legendas ou as somas do documento sustentam que é o mesmo trabalho de campo. Remedição das mesmas árvores em outro ano é observação nova. Item de dieta e parasita não repetem a linha do animal. Uma principal também pode trazer porcentagem, densidade ou ausência, então confira `value_kind` antes de somar.

Nomes e coordenadas ficam exatamente como impressos. `scientificName` traz a autoria, o qualificador e qualquer erro de grafia da fonte; o GBIF interpreta. `stateProvince` também vem como impresso, então é "MG" em alguns documentos e "Minas Gerais" em outros. `verbatimEventDate` guarda a data impressa. `eventDate` é a data ou o intervalo em ISO tirado dela, preenchido em 6.239 ocorrências, e `eventDate_derivation` diz como. Data impressa ambígua deixa `eventDate` vazio. A coordenada impressa fica em `verbatimCoordinates`. `decimalLatitude` e `decimalLongitude` são derivadas dela e valem para 4.189 ocorrências: em 1.500 o ponto é do próprio evento, e em 2.689 é de um evento acima, a uma distância desconhecida. `coordinate_derivation` diz qual é o caso.

`basisOfRecord` vem de `material_fate`, o que o documento imprime sobre o material. Só `deposited_in_collection` vira PreservedSpecimen; `released_or_observed`, `vouchers_not_tied_to_records` e `not_stated` viram HumanObservation, e também o evento que não imprime o destino do material. Os 8 documentos do piloto não têm esse campo, e o valor vem de uma lista por documento em `merge.py`. Ausência é sempre HumanObservation, e armadilha fotográfica é MachineObservation. `basisOfRecord_source` diz qual regra foi usada.

## Como foi feito

1. **Coleta.** Os agentes percorreram os repositórios abertos da Embrapa pelo OAI-PMH e buscaram nos repositórios DSpace de universidades, leram a página do registro e o PDF de cada candidato e registraram cada um que não entrou, com o motivo. Só entrou documento cujos registros não estão no GBIF: cada candidato passou por uma busca de dataset pelo título, uma busca de ocorrência de 3 espécies da própria tabela numa caixa em volta do local (e nos anos impressos, quando há) e uma busca do sobrenome de cada autor na mesma caixa, com cada acerto olhado à mão. O resultado dessa conferência para cada documento está em `data/sources.csv`. O piloto leu 40 candidatos e ficou com 8; a segunda rodada leu 49 e ficou com 20; a terceira ficou com mais 20. Os repositórios do ICMBio e do INPA não responderam nas duas primeiras.
2. **Duas transcrições independentes.** Dois agentes por publicação transcreveram os eventos (local, data, coordenada, habitat, protocolo, esforço, coletores, destino do material), um inventário das tabelas e figuras e cada célula de espécie num schema fixo, sem ver o trabalho um do outro, copiando nomes, datas e números exatamente como impressos.
3. **Comparação e arbitragem.** Um script pareou as duas transcrições evento por evento e registro por registro e listou cada divergência e cada item presente em só uma delas. Cada caso foi resolvido conferindo o PDF, com a página como evidência. Da segunda rodada em diante, cada documento ainda passou por uma conferência à parte do local, da data e do método de cada tabela, para pegar o erro de contexto que as duas transcrições cometem juntas.
4. **Conferência de nomes.** Os nomes distintos foram mandados como impressos para o match de espécies do GBIF, com o reino de cada tabela. Morfoespécie ("Ataenius sp.1") vai só com o gênero, porque o match aproximado escolheria uma espécie real pela semelhança das letras. Nada no dataset mudou com isso.
5. **Releitura completa (terceira rodada).** Outros agentes, sem ver as etapas anteriores, releram no PDF os 6.133 registros da rodada. Saíram 508 correções em 16 documentos, a maioria informação da página que a tabela tinha perdido.
6. **Repetições.** Dois agentes por documento marcaram as repetições sem ver o trabalho um do outro. Concordaram em 7.878 das 8.983 linhas (87,7%), e 753 das 1.105 diferenças vieram de uma regra pouco clara num documento só (queiroz2008). Um terceiro resolveu as diferenças na página. Por fim, outros agentes revisaram os 30 documentos com repetição e mais alguns sem, e acharam 2 linhas erradas, já corrigidas.

## Qual a precisão

- **Releitura cega (novembro de 2026):** um terceiro leitor, sem ver o dado publicado, leu de novo no PDF 100 registros sorteados da v2.0.0: nenhum tinha erro. Nos 13 datasets do Open Tables (1.297 registros) a taxa foi de 1,5 erro de valor e 10 de contexto por mil registros, e nenhum número foi lido errado ([detalhes, em inglês](https://github.com/paper-rerun/paper-rerun/blob/main/measurements/blind-reread-2026-11.md)).
- **Terceira rodada:** antes da arbitragem, uma transcrição sozinha acertou por inteiro 91,6% dos registros, e a outra 93,4%. Nenhuma letra ou algarismo foi lido errado, até onde a comparação, a arbitragem e a releitura mostram. Em 46 casos, em 15 documentos, as duas concordaram no mesmo erro de contexto, e eles foram corrigidos. Todos os agentes são o mesmo modelo, então um erro que ele tenda a repetir pode ter passado.
- **Nomes e números (v2.0.0):** nos 2.839 registros pareados, nenhuma letra de nome foi lida errado em nenhuma das duas transcrições. Um algarismo foi lido errado uma vez, no piloto (miranda1982 Fig. 13, "0,18" lido como "0,16"), e corrigido. Os nomes aproximados no GBIF são grafia da fonte (*Anisostremus* por *Anisotremus*, *Goupia glaba*), lida igual pelas duas transcrições.
- **Registros inteiros (v2.0.0):** contando os registros que cada uma deixou de fora, uma transcrição sozinha acertou por inteiro 81,2% dos registros da rodada, e a outra 92,0% (98,5% e 77,8% no piloto). Quase todo erro vem de uma regra perdida num documento inteiro, como um cabeçalho de coluna cortado, a legenda de um código copiada no registro ou uma métrica derivada tomada por contagem. Sem esses casos, as duas ficam perto de 94% na rodada. As divergências foram resolvidas conferindo o PDF, então o dataset não depende de nenhuma das duas transcrições sozinha.
- **Erros de contexto (v2.0.0):** na rodada, em 12 casos em 9 documentos as duas transcrições concordaram no evento, no método ou no habitat errado de um bloco de registros (459 ocorrências). A conferência de contexto pegou os 12, e 11 foram corrigidos. O que sobra: as 12 árvores das descrições de sítio de lopes2010 herdam o protocolo de coleta de abelhas do evento do estudo, porque o schema usado neles não deixava bloquear essa herança.
- **Limites conhecidos:**
  - 4.794 ocorrências não têm coordenada decimal: o documento não imprime nenhuma, imprime uma faixa em vez de um ponto (sandel2000 e silva2006, por exemplo) ou um valor impossível, ou só traz os pontos nos eventos abaixo do da linha.
  - `eventDate` está vazio em 2.744 ocorrências, porque o documento não imprime a data (960), ou ela é ambígua ou está num formato que a junção não lê, como uma lista de datas soltas (1.784).
  - 106 ocorrências têm `name_status` `incomplete_in_print`: a linha não imprime nome de espécie, ou o nome está abreviado ou ilegível.
  - 41 registros de nunes2009 (aves) juntam observação de campo dos autores e literatura citada: `record_origin` é `mixed`, e a fonte de cada um está em `printed_code` e `code_meaning`. Da rodada em diante, uma célula que junta fontes vira um registro por fonte.
  - nunes2009 (aves) é um recorte: só as páginas 11 a 13 da lista de espécies foram usadas.
  - miranda1982 é um documento escaneado sem camada de texto útil. Foi lido a partir da imagem da página, e nele não rodam a busca de texto copiado nem a de aviso de direitos.

Por enquanto o dataset não está publicado no GBIF.

## Licença e citação

- O dataset (os arquivos CSV, o schema e os scripts) é publicado sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Por favor, cite as publicações originais listadas em `data/sources.csv` e também este dataset. Cada linha também traz a sua fonte em `bibliographicCitation` e o aviso de licença dessa fonte em `license`.
- As publicações não são redistribuídas. Os repositórios da Embrapa exibem um aviso CC BY-NC-ND 4.0 na página de todo registro, e não uma licença do item, e vários folhetos da Embrapa trazem "Todos os direitos reservados". Artigos de periódico mantêm os próprios termos. Entre os 20 documentos de universidades, 15 trazem só "Acesso Aberto", sem licença Creative Commons, braga2008 não traz aviso nenhum e os outros 4 mostram uma licença Creative Commons. Aqui são usadas só as ocorrências, que são fatos, e citações curtas.

Erros ou registros que faltam: por favor, [abra uma issue](https://github.com/paper-rerun/biodiversity-inventories-br/issues).

## Como este dataset foi feito

Este dataset foi montado por agentes de IA (Claude, da Anthropic) num computador doméstico e revisado por uma pessoa antes da publicação. Nenhum valor foi estimado ou digitado à mão: cada um foi transcrito do PDF original duas vezes, de forma independente, e cada divergência foi conferida na página. O método e os scripts estão em `method/`. Como funciona o projeto como um todo (em inglês): https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contato: Filipe Tessaro, pelas issues deste repositório.
