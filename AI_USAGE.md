# AI 사용 기록

AI는 개념 질문과 직접 작성한 코드의 오류 원인을 확인할 때 사용할 수 있습니다. 미작성 빈칸, 과제 전체, 평가 사례나 선택 심화의 설계를 대신 완성해 달라고 요청하지 않습니다. 실제 실행 결과를 만들거나 고쳐 달라고 요청하지 않습니다.

사용하지 않았다면 아래에 사용하지 않음이라고 적으세요. 사용했다면 필요한 만큼 기록하세요. API 키나 원문 개인정보를 대화에 넣지 않습니다.

사용 도구: 클로드

질문과 관련 함수:

필수1 물어본항목
1. def build_index(chunks, embedder):
-> models.PointStruct에러 exception이 발생하여 질문.
-> payload에 chunks그대로 넣어서 에러발생하여 질문.

2. def normalize_enter_space(message):
-> 필수1 다풀었는데 통과과 되지 않음. 
-> 클로드로 확인결과 예시에 .strip()을 사용한 결과가 있는데, 설명에는 연속공백만 수정하라는 내용이 있어 참고하여 변경

3. def search(client, embedder, question, category, top_k=2):
-> models.FieldCondition에 key를 metadata.status, metadata.category로 하여 통과되지 않음.  확인결과 청킹시 dict key가 그냥 status, category로 사용하고있었음.



필수2 물어본항목
1. def rewrite_query(question, aliases):
-> 사전별칭을 정식명칭으로 바꾸라고했는데, 사전별칭이랑 정식명칭이 어떤값을 말하는건지 몰라 ai에게 질문
-> aliases에 들어있었음...

2. def make_golden():
-> 질문이 이해가 안되어 ai에게 질문내용정리요청




이해한 내용: 대부분 질문에 대해 이해되지 않아 ai로 확인요청하였습니다.
필수1 시작시간 : 13:00 // 완료시간 : 15:40  총 2시간40분 소요.
필수2 약 2시간정도 하고 이후 문제 포기. 사유 : 컨디션이 안좋아 과제포기.

직접 수정한 부분: 질문과 관련 함수에 작성하였습니다.

다시 실행한 명령과 확인 결과:
2. def normalize_enter_space(message):
-> .strip()을 사용하지 않고 테스트하였다가, ai로 확인 후 .strip()추가하여 진행


