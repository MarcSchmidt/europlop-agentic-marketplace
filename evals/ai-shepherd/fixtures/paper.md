# Finding Your Way in Old Code: A Pattern Language for Onboarding Developers into Legacy Codebases

**Lena Hartwig**
Hochschule Nordwald, Department of Computer Science, Germany
lena.hartwig@hs-nordwald.example

**Tomás Ferreira**
Brightwater Software Labs, Porto, Portugal
tomas.ferreira@brightwater.example

## Abstract

New developers who join a team that maintains a legacy codebase often need months before they can change the code with confidence. The code is large, the documentation is old, and the people who know the system are busy with their own work. In this paper we present five patterns that help teams bring new developers up to speed in such an environment. The patterns are Guided First Commit, Codebase Tour, Living Glossary, and Onboarding Buddy. Together they form a small pattern language that moves a newcomer from the first day to the first independent change. The patterns are based on our experience in industry projects and in a university course on software maintenance. We describe each pattern in a common form and show how the patterns connect to each other.

**Keywords:** onboarding, legacy code, software maintenance, knowledge transfer, organizational patterns, pattern language

## 1 Introduction

Most software developers do not start their careers on a green field. They join a team that maintains an old system, written by people who have left, around business rules that are documented mainly in the code itself. Feathers calls such code "code without tests" [Feathers 2004], but for a newcomer the missing tests are only one part of the difficulty. The bigger part is that the newcomer does not know where to look, whom to ask, and which words the team uses for which things.

One of us (Tomás) has led maintenance teams for insurance and logistics systems for more than ten years. The other (Lena) teaches a course on software maintenance in which students work for one semester on a real legacy system of an industry partner. In both settings we saw the same failure: the newcomer reads code for weeks, feels lost, does not want to disturb the experienced developers, and finally makes a first change that is either trivial or risky. We also saw teams that did much better. This paper describes what those teams did.

### 1.1 Audience

This paper is for the people who are responsible for bringing a new developer into a team: team leads, senior developers, and engineering managers. It is also useful for newcomers themselves, because several of the patterns can be started by the newcomer if the team does not start them.

### 1.2 Scope

We focus on small teams of three to eight developers that maintain one legacy system together. The team may be co-located, remote, or hybrid. We do not address large organizations that have a dedicated training department or a formal onboarding program, because such organizations have other forces and other resources. We also do not address the technical side of setting up a development enviroment; we assume that the newcomer can build and run the system locally, even if this took some effort.

By "legacy codebase" we mean a system that is in production, that has been changed by many people over many years, and whose current team does not fully understand all of its parts.

### 1.3 Pattern Form

We use a form that is common at EuroPLoP and that follows the advice of Meszaros and Doble [Meszaros & Doble 1998] and Wellhausen and Fiesser [Wellhausen & Fiesser 2011]. Each pattern has a name, a context, a problem in bold, a list of forces, a solution whose core sentence is in bold, consequences, known uses, and related patterns. Pattern names are written in small capitals in the printed version and in italics here. This is our first pattern paper, and we have written it with the shepherding process in mind as Harrison describes it [Harrison 1999].

## 2 Pattern Language Overview

Table 1 gives a short summary of the four patterns. The problem column gives the problem in one sentence, and the solution column gives a thumbnail of the solution.

**Table 1.** The patterns in this language.

| Pattern | Problem | Solution (thumbnail) |
|---|---|---|
| *Guided First Commit* | A newcomer does not build confidence and practical knowledge without a real early change. | Let the newcomer pick any open bug from the issue tracker and fix it during the first week. |
| *Codebase Tour* | The structure of a legacy system is not visible in its source tree. | Walk the newcomer through two or three real runtime paths of the system in short sessions. |
| *Living Glossary* | The team and the code use terms that newcomers do not understand. | Keep a short glossary file next to the code and let newcomers add every term they had to ask about. |
| *Onboarding Buddy* | Newcomers have nobody who answers their many small questions. | Give each newcomer one named person to ask during the first weeks. |

Figure 1 shows how the patterns connect. An arrow from one pattern to another means that the first pattern creates the context in which the second pattern is useful.

```
            Onboarding Buddy
                   |
                   v
             Codebase Tour  ------>  Living Glossary
                   |
                   v
           Guided First Commit
```

**Fig. 1.** Relationships between the patterns.

*Onboarding Buddy* is the entry point of the language. On the first day, the newcomer gets a buddy, and the buddy is the person who gives the *Code Base Tour*. The *Codebase Tour* then leads to *Living Glossary*: the terms that come up during the tour become the first entries in the glossary, and the newcomer is the person who writes them down. The tour also prepares the newcomer for the *Guided First Commit*, because after the tour the newcomer knows at least one path through the system well enough to change something on it.

The language is not a strict sequence: *Living Glossary* grows during the whole onboarding period, and the buddy stays available after the first commit. But Figure 1 shows the order in which we recommend a team starts the patterns.

## 3 Guided First Commit

### Context

A team maintains a legacy system. A new developer has joined the team in the last few days. The newcomer can build and run the system locally and has perhaps seen some parts of it from the outside, as a user. The newcomer has not yet changed any code in the system, and nobody has yet asked them to.

### Problem

**A newcomer who does not make a real change early does not build the confidence and the practical knowledge that are necessary to work in the codebase.**

### Forces

- *Real changes teach, but real changes are risky.* Only a change that goes through the full delivery path (code, test, review, build, deployment) shows the newcomer how the team really works. But a real change in a legacy system can break things that nobody expected, and the newcomer is the person least able to see this.
- *Early is better, but the newcomer knows little.* The earlier the first change, the faster the newcomer feels part of the team. But in the first week the newcomer does not know enough to choose a safe change alone.
- *A meaningful task motivates, a trivial task does not.* Fixing a typo in a comment is safe, but it teaches nothing and can feel like a test of patience. A change that a user will notice is motivating, but it is harder to find one that is also small.
- *Experienced developers are busy.* Someone must prepare the task and help the newcomer. That time is taken from the regular work of the team, which is often already late.
- *Prepared tasks get old.* A task that was selected for a newcomer three months ago may no longer be relevant, or someone else may have fixed it in the meantime.

### Solution

**Before the newcomer arrives, prepare one small, real change that touches the full delivery path, and let the newcomer take it from ticket to production with a guide at their side.**

A good first change has four properties. First, it is real: a user, an operator, or another developer will see the result. Second, it is small: it touches one module, and an experienced developer could do it in less than an hour. Third, it is covered: there is at least one automated test near the change, or the guide can write one together with the newcomer, in the sense of a characterization test [Feathers 2004]. Fourth, it goes through every step of the delivery path that every other change goes through, including code review and deployment.

The guide is usually the newcomer's *Onboarding Buddy*, but it can be any experienced developer. The guide does not write the code. The guide is present at the important moments: finding the place to change, running the tests, opening the pull request, and deploying. At each moment the guide explains what the team normally does and why.

Keep two or three candidate tasks ready at any time, and mark them with a label such as `first-commit` in the issue tracker. Review the list once a month and remove tasks that are no longer relevant. When the newcomer arrives, let them choose one of the prepared tasks. The choice gives the newcomer a small amount of ownership, and the preparation keeps the risk low.

### Consequences

Benefits:

- The newcomer sees the full delivery path in the first week and learns the real process, not the documented one.
- The newcomer gets a feeling of success early, which makes it easier to ask questions later.
- The team finds gaps in its own process, for example missing build documentation or a review step that nobody remembers, because the newcomer asks about every step.
- The newcomer will recieve their first code review on a change that is small and well prepared, so the review is a good example of how the team gives feedback.

In all teams in which we applied the pattern, newcomers reported that the first commit was the moment when they started to feel like real members of the team.

### Known Uses

At Brightwater Software Labs, the claims team maintains an insurance claims system of about 1.2 million lines of Java and PL/SQL, parts of which date back to 2003. Before the team used this pattern, newcomers typically made their first production change after five to seven weeks. In 2024 the team started to keep a `first-commit` label in its issue tracker. One of the first newcomers, a developer who had come from a mobile app company, picked a task to correct the validation message for Portuguese postal codes, which told users that "1000-001" was invalid because of the hyphen. The change was four lines of Java and one new unit test. With her guide next to her, she found the validation class by following the message text through two resource files, ran the old and new test, and opened her pull request on day two. The change went to production with the regular release on day four. She printed the screenshot of the corrected message and put it on the wall next to her desk, and it is still there. Since then, the median time to the first production change in the team has been six working days.

In Lena's software maintenance course at Hochschule Nordwald, each student team gets a list of six prepared first tasks for the legacy system of the industry partner in the second week of the semester. Each team must take one task through the partner's full review process. The teaching assistants act as guides.

### Related Patterns

*Codebase Tour* usually comes before this pattern and gives the newcomer the mental model they need to find the place to change. *Onboarding Buddy* provides the guide. Feathers' characterization tests [Feathers 2004] help when the chosen change has no test nearby.

## 4 Codebase Tour

### Context

A newcomer has joined a team that maintains a legacy system. The newcomer has access to the source code and can run the system. The system is too large to read from start to end, and its folder structure reflects the history of the project more than the way the system works at runtime.

### Problem

**The structure of a legacy system is not visible in its source tree, so a newcomer who reads the code alone forms a wrong or incomplete mental model.**

### Forces

- *Breadth versus depth.* A newcomer needs an overview of the whole system to know where things are. But an overview without depth stays abstract, and the newcomer forgets it quickly. A deep walk through one part is memorable, but it leaves the rest of the system dark.
- *Only experts know the real paths, and experts are scarce.* The people who know how a request really flows through the system are the same people who are needed for urgent production problems. Every hour they spend with a newcomer is an hour that is missing elsewhere.
- *Live explanation versus reusable material.* A live session lets the newcomer ask questions at the moment of confusion. A recorded or written tour can be reused for the next newcomer, but it cannot answer questions, and it gets old as the code changes.
- *Newcomers do not know what they do not know.* A newcomer who reads code alone cannot ask about a part of the system whose existence they do not suspect, such as a nightly batch job or a database trigger. But a tour that tries to show everything overwhelms the newcomer.
- *The truth is in the running system.* The documentation and the diagrams describe how the system was planned. The running system shows how it works today. Showing the running system, however, needs a working environment and some preparation.

### Solution

**Let an experienced developer walk the newcomer through two or three real runtime paths of the system, from the entry point to the database and back, in short sessions.**

Choose paths that matter for the business and that the newcomer will meet soon, for example "a customer submits a claim" or "the nightly payment run". For each path, the experienced developer starts the system, triggers the path, and follows it in the debugger or in the logs, while the newcomer drives the keyboard. The experienced developer names each component as it appears, explains why it is there, and mentions the surprises: the place where the code calls a stored procedure, the class that nobody dares to touch, the configuration flag that changes everything.

Keep each session short, about 60 to 90 minutes, and plan no more than one session per day. The typical structure of one tour session is shown in Figure 2. After each session, the newcomer draws the path from memory on one page. The errors in the drawing show what the newcomer did not understand.

Record the sessions if the team agrees. The recordings are not a replacement for the live tour, but the newcomer can watch them again, and the next newcomer can watch them before their own tour to come with better questions.

### Consequences

Benefits:

- The newcomer gets a mental model that is based on the real running system and not on old documentation.
- The newcomer learns the tools of the team (debugger, log search, database client) in a realistic setting.
- The drawing step gives quick feedback about what the newcomer understood.
- The experienced developer often finds things during the tour that they had forgotten or that have changed.

Liabilities:

- The tour costs several hours of an experienced developer's time in the first two weeks.
- Two or three paths do not cover the whole system. The newcomer can believe that they understand more than they do.
- The tour depends on the knowledge of one person. If that person has a wrong model of a part of the system, the newcomer inherits it.
- Recordings get old. A recording of a path that has since changed can do more harm than good if nobody marks it as outdated.

### Known Uses

At Brightwater Software Labs, the claims team gives every newcomer a recorded tour of three paths: claim submission, claim assessment, and the monthly reinsurance export. Newcomers told us that the reinsurance export, which is invisible in daily work, surprised them most.

In the software maintenance course at Hochschule Nordwald, a developer of the industry partner gives each student team a two-hour tour of the system in the first week. In the semesters in which the partner developer let the students drive the debugger, the student teams made their first change on average one week earlier than in the semesters with a slide presentation.

### Related Patterns

*Onboarding Buddy* usually gives the tour. *Living Glossary* must already exist before a *Codebase Tour* can work well: the tour uses the glossary as its vocabulary, and without it the experienced developer uses terms that the newcomer cannot look up. Introduce *Living Glossary* first. *Guided First Commit* follows the tour and often takes place on one of the paths of the tour.

## 5 Living Glossary

### Context

A team maintains a legacy system that implements a complex business domain. The code and the team use many terms that are not obvious to an outsider: business terms, abbreviations, names of old subsystems, and nicknames for parts of the code. Often the code mixes two natural languages, for example German table names and English class names, or uses abbreviations such as `VTR` or `KdNr` whose meaning nobody has written down.

### Problem

**Newcomers do not understand the terms that the team and the code use, and the meaning of these terms is not written down anywhere.**

### Forces

- *A shared vocabulary makes communication faster.* When everybody uses the same word for the same thing, discussions are shorter and misunderstandings are fewer.
- *A glossary helps newcomers to read the code.* If newcomers can look up an abbreviation in a class name, they understand the class faster.
- *Writing terms down makes knowledge visible.* Knowledge that exists only in the heads of experienced developers becomes available to the whole team.
- *A glossary in the repository is versioned with the code.* When a term changes, the change is visible in the history together with the code that changed.
- *Newcomers feel more confident when they can look up terms.* They do not have to ask the same question twice, and they do not feel that they are disturbing others.

### Solution

**Keep a short glossary file in the repository next to the code, and make it the newcomer's job to add every term they had to ask about.**

The glossary is a plain text or Markdown file in the root of the repository, for example `GLOSSARY.md`. It is not a wiki page, because wiki pages are separated from the code and are rarely updated. Each entry has the term, its meaning in the business domain, its meaning in the code if that is different, and one example of where it appears.

When a newcomer meets a term in a code review, in a stand-up meeting, in a class name, or in a database column, and cannot find it in the glossary, the newcomer asks a team member, writes a short entry with the term, its meaning in the business domain, its meaning in the code if that is different, and one example of where it appears, and then adds the entry to the glossary file in the same pull request as their current work, so that the glossary grows exactly where the gaps are.

Do not try to write a complete glossary in advance. Experts write down the terms that they think are difficult, and these are rarely the terms that newcomers have trouble with. Start with five to ten terms, and let the file grow.

Experienced developers review the glossary entries as part of the normal code review. If two team members disagree about the meaning of a term, the disagreement goes into the entry.

### Consequences

Benefits:

- Newcomers can look up terms without asking, and the questions they do ask improve the glossary for the next newcomer.
- The glossary contains the terms that are really difficult, not the terms that experts guess are difficult.
- Disagreements about terms become visible and can be resolved.
- The newcomer contributes something of value to the team from the first days.

Liabilities:

- A glossary that only newcomers write can contain errors. Review helps, but reviewers do not always read glossary changes carefully.
- The glossary grows and can become long and unsorted. Someone must clean it up from time to time.
- Teams that use a wiki for all documentation may resist a second place for documentation.

### Known Uses

We have not yet applied this pattern in its full form. At Brightwater Software Labs, we plan to try this in the claims team in the next quarter, starting with the two developers who will join in January. We will put a `GLOSSARY.md` file in the root of the claims repository and ask the newcomers to add every term they need to ask about during their first two months. We expect that the file will contain between 50 and 100 entries after the two months, and we will report the results at a later conference.

### Related Patterns

*Codebase Tour* builds on this pattern: the tour needs the glossary as a shared vocabulary. *Onboarding Buddy* is the person whom the newcomer usually asks about a term before adding it. The idea of a shared language between developers and domain experts is described by Evans as the Ubiquitous Language [Evans 2003]; *Living Glossary* is a lightweight way to discover such a language in a legacy system where it was never made explicit.

## 6 Onboarding Buddy

### Context

A newcomer has joined a team that maintains a legacy system. The team is busy with feature work and production support. The newcomer has many small questions every day: where a file is, why a test fails, which meeting is important, whom to ask about the database.

### Problem

**Newcomers in a legacy team do not have an onboarding buddy whom they can ask.**

### Forces

- *Questions interrupt.* Each question to an experienced developer breaks their concentration. A newcomer who asks ten questions a day to five different people disturbs the whole team.
- *Newcomers hesitate to ask.* Many newcomers, especially those who are new to the profession, do not want to look incompetent. They spend hours on a question that someone else could answer in two minutes.
- *Knowledge is spread.* No single person knows everything about a legacy system. A newcomer who asks only one person gets only one view.
- *Personal fit matters.* The relationship between a newcomer and the person they ask works only if both feel comfortable. This cannot be fully planned.
- *Social integration is part of onboarding.* A newcomer must learn not only the code but also the unwritten rules of the team: how to give feedback, when to escalate, who decides what.

### Solution

**Assign each newcomer to one named buddy from a dedicated onboarding team of five experienced developers, who spend half of their working time on onboarding during the newcomer's first eight weeks.**

The onboarding team is a stable group. Its members are chosen for their knowledge of the system and for their patience, and they rotate the buddy role among themselves so that no member has more than two newcomers at the same time. The buddy is the first person the newcomer asks about anything. If the buddy does not know the answer, the buddy finds the right person and introduces the newcomer to them, so that the newcomer slowly builds their own network in the team.

The buddy and the newcomer meet every day for fifteen minutes in the first two weeks and twice a week after that. In these meetings, the newcomer brings questions that came up, and the buddy asks what the newcomer has learned. The buddy also gives the *Code Base Tour* and acts as the guide for the *Guided First Commit*.

### Consequences

Benefits:

- The newcomer has one clear address for questions, so the interruptions are concentrated on one person who has planned time for them.
- The newcomer is introduced to other team members in a natural way.
- The members of the onboarding team become better at explaining the system, which helps the whole team.

Liabilities:

- The onboarding team is a large investment. Five experienced developers at half time is a significant part of the capacity of a team.
- The newcomer depends on the quality of one buddy. A buddy who is impatient or who is often absent can make onboarding worse than no buddy at all.
- Members of the onboarding team can become tired of the role if there are many newcomers in a short time.

### Known Uses

At Brightwater Software Labs, the onboarding team for the claims and the policy systems has five members. They were selected in 2023 and have since onboarded fourteen developers. The onboarding team meets once a month to share what worked and what did not.

At a mid-sized bank in Portugal, new developers in the core banking team get a "padrinho" (godfather) for their first three months. The padrinho is always a senior developer from a different sub-team, so that the newcomer also gets a view from outside their immediate area.

### Related Patterns

The buddy gives the *Codebase Tour* and guides the *Guided First Commit*. The buddy is also the first person to ask before adding a term to the *Living Glossary*. Coplien and Harrison describe *Apprenticeship* [Coplien & Harrison 2004], in which a newcomer learns by working with an experienced developer over a longer period; *Onboarding Buddy* is a shorter and lighter form of this relationship. Manns and Rising describe *Mentor* [Manns & Rising 2004] for people who introduce a new idea into an organization; the role of the onboarding buddy is similar, but its subject is the team and the system, not a new idea.

## 7 Related Work

Patterns for organizations and teams have a long history. Alexander and his colleagues showed that patterns at different scales can form a language in which each pattern helps to complete larger patterns and is completed by smaller ones [Alexander et al. 1977]. Coplien and Harrison applied this idea to software organizations and described many patterns about roles, communication, and the growth of teams [Coplien & Harrison 2004]. Several of their patterns, such as *Apprenticeship*, touch on onboarding, but they do not focus on the special difficulties of legacy code.

Feathers describes many techniques for working with legacy code, such as characterization tests and seams [Feathers 2004]. His book addresses the developer who must change legacy code, but it assumes that this developer already knows the system to some degree. Our patterns address the step before: how a developer gets to the point where Feathers' techniques can be applied.

Onboarding in software teams has been studied from several angles. In empirical studies, it was found that newcomers are often slowed down by missing documentation and by a lack of social contact [Smith 2015]. Mentoring was identified as one of the most effective measures, and it was observed that the effect is strongest when the mentor is given explicit time for the role. Legacy systems were not specifically addressed in most of these studies, and onboarding was usually treated as a general human-resources topic. The patterns in this paper are intended to be applied in a narrower context.

## 8 Conclusion

We have presented a small pattern language for onboarding developers into a legacy codebase. *Onboarding Buddy* gives the newcomer a person to ask. *Codebase Tour* gives the newcomer a mental model of the running system. *Living Glossary* gives the newcomer, and the team, a shared vocabulary. *Guided First Commit* gives the newcomer an early experience of success and shows them the real delivery path.

None of these patterns is new on its own. Our contribution is to describe the forces that make these practices work or fail in the context of legacy code.

In future work, we want to add patterns for the later phase of onboarding, collect more known uses, and report the results of our planned trial of *Living Glossary*.

## Acknowledgements

We thank our shepherd, [shepherd name], for valuable feedback on earlier versions of this paper. We also thank the members of the claims team at Brightwater Software Labs and the students of the software maintenance course at Hochschule Nordwald, who shared their onboarding experiences with us.

## References

1. Alexander, C., Ishikawa, S., Silverstein, M.: A Pattern Language: Towns, Buildings, Construction. Oxford University Press, New York (1977)
2. Coplien, J.O., Harrison, N.B.: Organizational Patterns of Agile Software Development. Pearson Prentice Hall, Upper Saddle River (2004)
3. Evans, E.: Domain-Driven Design: Tackling Complexity in the Heart of Software. Addison-Wesley, Boston (2003)
4. Feathers, M.: Working Effectively with Legacy Code. Prentice Hall, Upper Saddle River (2004)
5. Harrison, N.B.: The Language of Shepherding: A Pattern Language for Shepherds and Sheep. In: Proceedings of the 6th Conference on Pattern Languages of Programs (PLoP 1999), Monticello, Illinois (1999)
6. Manns, M.L., Rising, L.: Fearless Change: Patterns for Introducing New Ideas. Addison-Wesley, Boston (2004)
7. Meszaros, G., Doble, J.: A Pattern Language for Pattern Writing. In: Martin, R.C., Riehle, D., Buschmann, F. (eds.) Pattern Languages of Program Design 3, pp. 529–574. Addison-Wesley, Reading (1998)
8. Wellhausen, T., Fiesser, A.: How to Write a Pattern? A Rough Guide for First-Time Pattern Authors. In: Proceedings of the 16th European Conference on Pattern Languages of Programs (EuroPLoP 2011). ACM, New York (2012)
