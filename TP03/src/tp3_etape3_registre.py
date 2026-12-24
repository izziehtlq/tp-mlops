import mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri('http://127.0.0.1:5000')
exp = mlflow.get_experiment_by_name('tp3-registre')
c = MlflowClient()
# menage : une ancienne execution interrompue etait restee a l'etat RUNNING
for r in c.search_runs([exp.experiment_id], "attributes.status = 'RUNNING'"):
    c.set_terminated(r.info.run_id, 'KILLED'); print('execution interrompue cloturee :', r.info.run_id[:8])
runs = mlflow.search_runs([exp.experiment_id], filter_string="attributes.status = 'FINISHED'",
                          order_by=['metrics.f1 DESC'])     # seulement les executions terminees
for _, r in runs.head(3).iterrows():                        # les 3 meilleures executions
    mv = mlflow.register_model(f"runs:/{r.run_id}/model", 'fraude')
    print('version', mv.version, '- F1', round(r['metrics.f1'], 4))
